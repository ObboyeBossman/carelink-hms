"""Automated unit tests for CareLink HMS core modules (HMS-03 to HMS-06)."""

import unittest
from src.appointments import AppointmentService
from src.auth import AuthService
from src.patients import PatientRegistry


class TestCareLinkHMS(unittest.TestCase):
    def test_staff_login_and_role_permissions(self) -> None:
        auth = AuthService()
        doc = auth.create_staff("Dr. Ama Mensah", "ama@carelink.org", "secret123", "DOCTOR")
        logged_in = auth.login("ama@carelink.org", "secret123")
        self.assertEqual(logged_in.staff_id, doc.staff_id)
        self.assertTrue(auth.can_perform(logged_in, "consult"))
        self.assertFalse(auth.can_perform(logged_in, "billing"))

    def test_invalid_login_rejected(self) -> None:
        auth = AuthService()
        auth.create_staff("Kofi Boateng", "kofi@carelink.org", "pass123", "NURSE")
        with self.assertRaises(PermissionError):
            auth.login("kofi@carelink.org", "wrongpass")

    def test_patient_registration_and_mrn_generation(self) -> None:
        reg = PatientRegistry()
        p1 = reg.register_patient("Akosua Darko", "1998-04-12", "Female", "0244123456", "NHIS-8821")
        p2 = reg.register_patient("Yaw Osei", "1985-11-02", "Male", "0209876543")
        self.assertTrue(p1.mrn.endswith("-0001"))
        self.assertTrue(p2.mrn.endswith("-0002"))
        self.assertEqual(reg.get_by_mrn(p1.mrn), p1)

    def test_patient_search_by_name_and_phone(self) -> None:
        reg = PatientRegistry()
        reg.register_patient("Akosua Darko", "1998-04-12", "Female", "0244123456")
        reg.register_patient("Yaw Osei", "1985-11-02", "Male", "0209876543")
        self.assertEqual(len(reg.search("akosua")), 1)
        self.assertEqual(len(reg.search("020987")), 1)
        self.assertEqual(len(reg.search("nobody")), 0)

    def test_appointment_booking_clash_and_checkin(self) -> None:
        svc = AppointmentService()
        appt = svc.book("CL-2026-0001", 1, "2026-12-23 09:00", "General checkup")
        self.assertEqual(appt.status, "BOOKED")
        with self.assertRaises(ValueError):
            svc.book("CL-2026-0002", 1, "2026-12-23 09:00", "Follow-up")
        checked = svc.check_in(appt.appointment_id)
        self.assertEqual(checked.status, "CHECKED_IN")
        self.assertEqual(len(svc.waiting_queue(1)), 1)


if __name__ == "__main__":
    unittest.main()
