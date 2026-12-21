"""CareLink HMS — Patient Registration, MRN & Search (HMS-04, HMS-05)."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Patient:
    patient_id: int
    mrn: str
    full_name: str
    date_of_birth: str
    gender: str
    phone: str
    nhis_number: str = ""
    address: str = ""


class PatientRegistry:
    def __init__(self) -> None:
        self._patients: dict[str, Patient] = {}
        self._next_id = 1

    def register_patient(
        self,
        full_name: str,
        date_of_birth: str,
        gender: str,
        phone: str,
        nhis_number: str = "",
        address: str = "",
    ) -> Patient:
        if not full_name.strip() or not phone.strip():
            raise ValueError("Full name and phone number are required.")
        if gender not in {"Male", "Female", "Other"}:
            raise ValueError("Gender must be Male, Female, or Other.")
        year = datetime.now().year
        mrn = f"CL-{year}-{self._next_id:04d}"
        patient = Patient(
            patient_id=self._next_id,
            mrn=mrn,
            full_name=full_name.strip(),
            date_of_birth=date_of_birth.strip(),
            gender=gender,
            phone=phone.strip(),
            nhis_number=nhis_number.strip(),
            address=address.strip(),
        )
        self._patients[mrn] = patient
        self._next_id += 1
        return patient

    def get_by_mrn(self, mrn: str) -> Patient | None:
        return self._patients.get(mrn.strip().upper())

    def search(self, query: str) -> list[Patient]:
        q = query.strip().lower()
        if not q:
            return []
        return [
            p
            for p in self._patients.values()
            if q in p.full_name.lower() or q in p.mrn.lower() or q in p.phone.lower()
        ]
