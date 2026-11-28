from datetime import timedelta

from odoo import fields
from odoo.exceptions import UserError, ValidationError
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

    def test_attendance_counts_and_session_capacity(self):
        coach = self.env['gym.coach'].create({
            'name': 'Attendance Test Coach',
        })
        members = self.env['gym.member'].create([
            {'name': 'Registered Member'},
            {'name': 'Present Member'},
            {'name': 'Cancelled Member'},
            {'name': 'Extra Member'},
        ])
        session = self.env['gym.session'].create({
            'name': 'Attendance Test Session',
            'coach_id': coach.id,
            'start_datetime': fields.Datetime.now(),
            'capacity': 2,
        })
        self.env['gym.session.attendee'].create([
            {
                'session_id': session.id,
                'member_id': members[0].id,
                'status': 'registered',
            },
            {
                'session_id': session.id,
                'member_id': members[1].id,
                'status': 'present',
            },
            {
                'session_id': session.id,
                'member_id': members[2].id,
                'status': 'cancelled',
            },
        ])

        self.assertEqual(session.registration_count, 2)
        self.assertEqual(session.present_count, 1)
        self.assertEqual(session.absent_count, 0)
        self.assertEqual(session.cancelled_count, 1)
        self.assertEqual(session.available_places, 0)

        with self.assertRaises(ValidationError):
            with self.env.cr.savepoint():
                self.env['gym.session.attendee'].create({
                    'session_id': session.id,
                    'member_id': members[3].id,
                })

    def test_state_transitions_follow_the_session_workflow(self):
        coach = self.env['gym.coach'].create({
            'name': 'Workflow Test Coach',
        })
        session = self.env['gym.session'].create({
            'name': 'Workflow Test Session',
            'coach_id': coach.id,
            'start_datetime': fields.Datetime.now(),
        })

        with self.assertRaises(UserError):
            with self.env.cr.savepoint():
                session.write({'state': 'done'})

        with self.assertRaises(UserError):
            with self.env.cr.savepoint():
                self.env['gym.session'].create({
                    'name': 'Invalid Initial State',
                    'coach_id': coach.id,
                    'start_datetime': fields.Datetime.now(),
                    'state': 'scheduled',
                })

        session.action_schedule()
        self.assertEqual(session.state, 'scheduled')
        session.action_start()
        self.assertEqual(session.state, 'in_progress')
        session.action_finish()
        self.assertEqual(session.state, 'done')

        with self.assertRaises(UserError):
            with self.env.cr.savepoint():
                session.action_cancel()

    def test_session_can_be_cancelled_before_completion(self):
        coach = self.env['gym.coach'].create({
            'name': 'Cancellation Test Coach',
        })
        session = self.env['gym.session'].create({
            'name': 'Cancellation Test Session',
            'coach_id': coach.id,
            'start_datetime': fields.Datetime.now(),
        })

        session.action_cancel()

        self.assertEqual(session.state, 'cancelled')
