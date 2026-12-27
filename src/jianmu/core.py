"""jianmu core: member registry, branch proposals, deterministic validation.

A governance tree: members register, propose branches under parents, and
branch validity is decided by reproducible checks (same tree state always
yields the same verdict). Standard library only.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

MAX_DEPTH = 8


@dataclass
class Member:
    member_id: str
    name: str
    joined_at: float = 0.0

    def __post_init__(self):
        if not self.joined_at:
            self.joined_at = time.time()


@dataclass
class Branch:
    branch_id: str
    proposer: str
    parent: str  # parent branch id, "root" for top-level
    title: str
    payload: str
    status: str = "open"  # open / merged / rejected
    verdict: str = ""


class GovernanceTree:
    """Registry + proposal tree with reproducible validation."""

    def __init__(self):
        self.members: Dict[str, Member] = {}
        self.branches: Dict[str, Branch] = {}
        self._next_id = 1

    # -- registry -------------------------------------------------------
    def register(self, member_id: str, name: str) -> Member:
        if member_id in self.members:
            raise ValueError("member already registered: %s" % member_id)
        if not member_id or not name.strip():
            raise ValueError("member_id and name are required")
        member = Member(member_id=member_id, name=name.strip())
        self.members[member_id] = member
        return member

    # -- proposals ------------------------------------------------------
    def propose_branch(self, proposer: str, parent: str, title: str, payload: str) -> Branch:
        if proposer not in self.members:
            raise ValueError("unknown proposer: %s" % proposer)
        if parent != "root" and parent not in self.branches:
            raise ValueError("unknown parent branch: %s" % parent)
        branch_id = "b%04d" % self._next_id
        self._next_id += 1
        branch = Branch(branch_id=branch_id, proposer=proposer, parent=parent,
                        title=title, payload=payload)
        self.branches[branch_id] = branch
        return branch

    # -- deterministic validation ---------------------------------------
    def validate(self, branch_id: str) -> List[str]:
        """Return a list of problems; empty list means the branch is valid.

        Purely a function of the current tree state: same state, same result.
        """
        problems: List[str] = []
        branch = self.branches.get(branch_id)
        if branch is None:
            return ["branch not found: %s" % branch_id]
        if not branch.title.strip():
            problems.append("title is empty")
        elif len(branch.title) > 120:
            problems.append("title longer than 120 chars")
        if not branch.payload.strip():
            problems.append("payload is empty")
        # duplicate sibling title
        for other in self.branches.values():
            if (other.branch_id != branch_id and other.parent == branch.parent
                    and other.title == branch.title and other.status == "open"):
                problems.append("duplicate sibling title: %s" % branch.title)
                break
        # depth limit
        depth, cursor = 0, branch.parent
        while cursor != "root":
            parent = self.branches.get(cursor)
            if parent is None:
                break
            depth += 1
            if depth > MAX_DEPTH:
                problems.append("branch depth exceeds %d" % MAX_DEPTH)
                break
            cursor = parent.parent
        return problems

    def decide(self, branch_id: str, approve: bool, reason: str = "") -> Branch:
        branch = self.branches[branch_id]
        if branch.status != "open":
            raise ValueError("branch already decided: %s" % branch_id)
        branch.status = "merged" if approve else "rejected"
        branch.verdict = reason or ("valid" if approve else "invalid")
        return branch

    def children(self, parent: str) -> List[Branch]:
        return [b for b in self.branches.values() if b.parent == parent]

    # -- persistence ------------------------------------------------------
    def to_dict(self) -> dict:
        return {
            "members": {k: vars(v) for k, v in self.members.items()},
            "branches": {k: vars(v) for k, v in self.branches.items()},
            "next_id": self._next_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "GovernanceTree":
        tree = cls()
        tree.members = {k: Member(**v) for k, v in data.get("members", {}).items()}
        tree.branches = {k: Branch(**v) for k, v in data.get("branches", {}).items()}
        tree._next_id = data.get("next_id", len(tree.branches) + 1)
        return tree
