"""CareLink HMS — Staff Authentication & Role Access (HMS-03)."""

import hashlib
from dataclasses import dataclass

VALID_ROLES = {"ADMIN", "DOCTOR", "NURSE", "RECEPTIONIST", "PHARMACIST", "LAB_TECH"}

ROLE_PERMISSIONS = {
    "ADMIN": {"manage_staff", "register_patient", "view_patient", "record_vitals", "consult", "dispense", "billing"},
    "DOCTOR": {"view_patient", "consult"},
    "NURSE": {"view_patient", "record_vitals"},
    "RECEPTIONIST": {"register_patient", "view_patient", "billing"},
    "PHARMACIST": {"view_patient", "dispense"},
    "LAB_TECH": {"view_patient"},
}


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


@dataclass
class StaffAccount:
    staff_id: int
    full_name: str
    email: str
    password_hash: str
    role: str
    is_active: bool = True


class AuthService:
    def __init__(self) -> None:
        self._users: dict[str, StaffAccount] = {}
        self._next_id = 1

    def create_staff(self, full_name: str, email: str, password: str, role: str) -> StaffAccount:
        role_upper = role.upper()
        if role_upper not in VALID_ROLES:
            raise ValueError(f"Unsupported role: {role}")
        key = email.strip().lower()
        if key in self._users:
            raise ValueError("A staff account with this email already exists.")
        account = StaffAccount(
            staff_id=self._next_id,
            full_name=full_name.strip(),
            email=key,
            password_hash=hash_password(password),
            role=role_upper,
        )
        self._users[key] = account
        self._next_id += 1
        return account

    def login(self, email: str, password: str) -> StaffAccount:
        key = email.strip().lower()
        account = self._users.get(key)
        if not account or not account.is_active:
            raise PermissionError("Invalid credentials or inactive account.")
        if account.password_hash != hash_password(password):
            raise PermissionError("Invalid credentials or inactive account.")
        return account

    def can_perform(self, account: StaffAccount, action: str) -> bool:
        return account.is_active and action in ROLE_PERMISSIONS.get(account.role, set())
