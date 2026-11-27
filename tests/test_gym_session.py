from datetime import timedelta

from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestGymSession(TransactionCase):

    def test_session_computes_end_time_and_available_places(self):
        coach = self.env['gym.coach'].create({
            'name': 'Session Test Coach',
        })
        start_datetime = fields.Datetime.now()
        session = self.env['gym.session'].create({
            'name': 'Strength Training',
            'coach_id': coach.id,
            'start_datetime': start_datetime,
            'duration_minutes': 90,
            'capacity': 12,
        })

        expected_end = (
            fields.Datetime.to_datetime(start_datetime)
            + timedelta(minutes=90)
        )
        self.assertEqual(session.end_datetime, expected_end)
        self.assertEqual(session.registration_count, 0)
        self.assertEqual(session.present_count, 0)
        self.assertEqual(session.absent_count, 0)
        self.assertEqual(session.cancelled_count, 0)
        self.assertEqual(session.available_places, 12)

    def test_session_rejects_non_positive_duration_and_capacity(self):
        coach = self.env['gym.coach'].create({
            'name': 'Validation Test Coach',
        })
        base_values = {
            'name': 'Invalid Session',
            'coach_id': coach.id,
            'start_datetime': fields.Datetime.now(),
        }

        with self.assertRaises(ValidationError):
            with self.env.cr.savepoint():
                self.env['gym.session'].create({
                    **base_values,
                    'duration_minutes': 0,
                })

        with self.assertRaises(ValidationError):
            with self.env.cr.savepoint():
                self.env['gym.session'].create({
                    **base_values,
                    'capacity': 0,
                })
