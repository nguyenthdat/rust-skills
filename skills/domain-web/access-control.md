# Access Control

RBAC decides by role ("editors may update"). ABAC decides by attributes of the user and the resource ("the owner may
update while it is not locked"). Most services need both.

| Situation | Use |
|-----------|-----|
| Rules change together with the code, a few roles | Rust enums and one `authorize` function |
| Rules change without a release, differ per customer, or must be reviewed by people outside the code | `cedar-policy` |
| Policies already written for Casbin in another language | `casbin` |

Start with the enums. Move to Cedar when the `match` becomes hard to review.

## Rules

- Deny by default. Access exists only where a rule grants it.
- Check in the service layer, on the resource just loaded. A route check knows the role, but not the owner or tenant.
- Compare the tenant first, and put it in the SQL as well: `WHERE id = $1 AND tenant = $2`.
- Take user, tenant and role from the verified session, never from the body, the query or a client header.
- Filter lists in the query, not after loading.
- Answer "not found" for another tenant's resource, so ids cannot be probed.
- Test the denials, not only the allowed cases.

## Plain Rust

A new role or action does not compile until someone decides what it may do, so do not add a `_` arm.

```rust,crates
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct UserId(pub u64);
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct TenantId(pub u64);

#[derive(Clone, Copy, Debug)]
pub enum Role { Viewer, Editor, Admin }

#[derive(Clone, Copy, Debug)]
pub enum Action { Read, Update, Delete }

/// Built by the authentication layer from a verified session, never from request fields.
pub struct Principal { pub user: UserId, pub tenant: TenantId, pub role: Role }

pub struct Document { pub owner: UserId, pub tenant: TenantId, pub locked: bool, pub text: String }

#[derive(Debug, PartialEq, Eq, thiserror::Error)]
pub enum AccessError {
    /// Also used for another tenant's document, so the answer does not reveal that it exists.
    #[error("not found")]
    NotFound,
    #[error("forbidden")]
    Forbidden,
}

/// Every allowed case is listed. Everything else is denied.
pub fn authorize(who: &Principal, action: Action, doc: &Document) -> Result<(), AccessError> {
    if who.tenant != doc.tenant {
        return Err(AccessError::NotFound);
    }
    let allowed = match (who.role, action) {
        (Role::Admin, Action::Read | Action::Update | Action::Delete) => true,
        (Role::Editor, Action::Read) => true,
        (Role::Editor, Action::Update) => doc.owner == who.user && !doc.locked,
        (Role::Viewer, Action::Read) => true,
        (Role::Editor, Action::Delete) | (Role::Viewer, Action::Update | Action::Delete) => false,
    };
    if allowed { Ok(()) } else { Err(AccessError::Forbidden) }
}

/// Service layer: HTTP, gRPC and jobs all come through here.
pub fn update_text(who: &Principal, doc: &mut Document, text: String) -> Result<(), AccessError> {
    authorize(who, Action::Update, doc)?;
    doc.text = text;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn only_the_owner_in_the_same_tenant_can_edit() {
        let mut doc = Document { owner: UserId(1), tenant: TenantId(1), locked: false, text: String::new() };
        let who = |user, tenant, role| Principal { user: UserId(user), tenant: TenantId(tenant), role };

        assert_eq!(update_text(&who(1, 1, Role::Editor), &mut doc, "a".into()), Ok(()));
        assert_eq!(update_text(&who(2, 1, Role::Editor), &mut doc, "b".into()), Err(AccessError::Forbidden));
        assert_eq!(update_text(&who(1, 2, Role::Admin), &mut doc, "c".into()), Err(AccessError::NotFound));
        assert_eq!(doc.text, "a");
    }
}
```

## Cedar

A request is allowed only if some `permit` matches and no `forbid` does. A policy that fails while it runs is skipped,
and that includes a `forbid`: validate against a schema and treat any reported error as a denial.

```rust,crates
use cedar_policy::{
    Authorizer, Context, Decision, Entities, EntityUid, PolicySet, Request, Schema, ValidationMode, Validator,
};
use std::error::Error;

const SCHEMA: &str = r#"
entity Tenant;
entity Role;
entity User in [Role] { tenant: Tenant };
entity Document { tenant: Tenant, owner: User, locked: Bool };
action Read, Update appliesTo { principal: User, resource: Document };
"#;

const POLICIES: &str = r#"
permit(principal in Role::"editor", action == Action::"Update", resource)
when { resource.owner == principal && !resource.locked };

forbid(principal, action, resource)
unless { principal.tenant == resource.tenant };
"#;

pub struct Policy { schema: Schema, policies: PolicySet }

impl Policy {
    /// Run at startup and in CI: a policy that does not match the schema is an error.
    pub fn load() -> Result<Self, Box<dyn Error>> {
        let (schema, _warnings) = Schema::from_cedarschema_str(SCHEMA)?;
        let policies: PolicySet = POLICIES.parse()?;
        let result = Validator::new(schema.clone()).validate(&policies, ValidationMode::Strict);
        if !result.validation_passed() {
            return Err(result.to_string().into());
        }
        Ok(Self { schema, policies })
    }

    /// `entities` holds the user and the document as just loaded from the database.
    pub fn is_allowed(
        &self, user: EntityUid, action: EntityUid, doc: EntityUid, entities: serde_json::Value,
    ) -> Result<bool, Box<dyn Error>> {
        let entities = Entities::from_json_value(entities, Some(&self.schema))?;
        let request = Request::new(user, action, doc, Context::empty(), Some(&self.schema))?;
        let answer = Authorizer::new().is_authorized(&request, &self.policies, &entities);
        // An error in a policy skips that policy, so a broken `forbid` must not pass as "allow".
        Ok(answer.decision() == Decision::Allow && answer.diagnostics().errors().next().is_none())
    }
}
```

This allows the owner in the same tenant to update. It denies another user, another tenant, and `Read`, which no policy
permits.
