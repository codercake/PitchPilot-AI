"""
PitchPilot AI — Org-aware scoping helper

Unified WHERE-clause builder so every list/read/write endpoint resolves the
same way: when an org context is selected the query filters by org_id,
otherwise it falls back to the user's personal workspace (user_id).
"""

from typing import Any

from sqlalchemy.sql.expression import BinaryExpression


def organizational_scope(model: Any, current_user: Any, org: Any | None) -> BinaryExpression:
    """
    Return the SQLAlchemy filter expression that scopes a query to the
    selected org (when one is provided) or to the current user otherwise.

    model:       the SQLAlchemy model class (must expose user_id and org_id)
    current_user: the authenticated User
    org:         an Organization or None (None => personal scope)
    """
    if org is not None:
        return model.org_id == org.id
    return model.user_id == current_user.id
