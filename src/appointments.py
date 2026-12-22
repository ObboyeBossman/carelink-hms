"""CareLink HMS — Doctor Appointment Booking & Queue (HMS-06)."""

from dataclasses import dataclass


@dataclass
class Appointment:
    appointment_id: int
    patient_mrn: str
    doctor_id: int
    scheduled_at: str
    status: str = "BOOKED"
    reason: str = ""


class AppointmentService:
    def __init__(self) -> None:
        self._appointments: dict[int, Appointment] = {}
        self._next_id = 1

    def book(self, patient_mrn: str, doctor_id: int, scheduled_at: str, reason: str = "") -> Appointment:
        slot_key = (doctor_id, scheduled_at.strip())
        for existing in self._appointments.values():
            if existing.status != "CANCELLED" and (existing.doctor_id, existing.scheduled_at) == slot_key:
                raise ValueError("Doctor already has an appointment booked at this time.")
        appt = Appointment(
            appointment_id=self._next_id,
            patient_mrn=patient_mrn.strip().upper(),
            doctor_id=doctor_id,
            scheduled_at=scheduled_at.strip(),
            status="BOOKED",
            reason=reason.strip(),
        )
        self._appointments[appt.appointment_id] = appt
        self._next_id += 1
        return appt

    def check_in(self, appointment_id: int) -> Appointment:
        appt = self._appointments.get(appointment_id)
        if not appt or appt.status != "BOOKED":
            raise ValueError("Only BOOKED appointments can be checked in.")
        appt.status = "CHECKED_IN"
        return appt

    def waiting_queue(self, doctor_id: int) -> list[Appointment]:
        return [
            a
            for a in self._appointments.values()
            if a.doctor_id == doctor_id and a.status == "CHECKED_IN"
        ]
