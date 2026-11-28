from datetime import timedelta

from odoo import fields
from odoo.exceptions import AccessError, ValidationError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestGymMember(TransactionCase):

    def test_member_can_be_created_without_email_or_user_account(self):
        member = self.env['gym.member'].create({
            'name': 'Standalone Gym Member',
        })

        self.assertFalse(member.email)
        self.assertFalse(member.user_id)
        self.assertTrue(member.registration_date)
        self.assertTrue(member.active)

    def test_member_email_and_birthdate_validation(self):
        with self.assertRaises(ValidationError):
            with self.env.cr.savepoint():
                self.env['gym.member'].create({
                    'name': 'Invalid Email Member',
                    'email': 'not-an-email',
                })

        with self.assertRaises(ValidationError):
            with self.env.cr.savepoint():
                self.env['gym.member'].create({
                    'name': 'Future Birthdate Member',
                    'birthdate': fields.Date.today() + timedelta(days=1),
                })

    def test_linked_user_is_not_managed_with_member_lifecycle(self):
        user = self.env['res.users'].sudo().with_context(
            no_reset_password=True
        ).create({
            'name': 'Existing Odoo User',
            'login': 'existing.gym.user',
        })
        member = self.env['gym.member'].create({
            'name': 'Linked Gym Member',
            'email': 'member@example.com',
            'user_id': user.id,
        })

        member.write({'phone': '555-0400'})
        self.assertEqual(user.phone, False)

        member.unlink()
        self.assertTrue(user.active)

    def test_receptionist_can_manage_members_and_coach_is_read_only(self):
        users = self.env['res.users'].sudo().with_context(no_reset_password=True)
        receptionist = users.create({
            'name': 'Gym Receptionist Test',
            'login': 'receptionist.test',
            'group_ids': [(6, 0, self.env.ref(
                'gym_management.group_gym_receptionist'
            ).ids)],
        })
        coach = users.create({
            'name': 'Gym Coach Test',
            'login': 'coach.test',
            'group_ids': [(6, 0, self.env.ref(
                'gym_management.group_gym_coach'
            ).ids)],
        })

        receptionist_members = self.env['gym.member'].with_user(receptionist)
        receptionist_record = receptionist_members.create({
            'name': 'Receptionist Managed Member',
        })
        receptionist_record.write({'phone': '555-0101'})
        receptionist_record.unlink()

        coach_visible_member = self.env['gym.member'].create({
            'name': 'Coach Visible Member',
        })
        coach_members = self.env['gym.member'].with_user(coach)
        coach_record = coach_members.browse(coach_visible_member.id)
        self.assertTrue(coach_record.read(['name']))
        with self.assertRaises(AccessError):
            coach_members.create({'name': 'Coach Created Member'})
        with self.assertRaises(AccessError):
            coach_record.write({'phone': '555-0202'})
