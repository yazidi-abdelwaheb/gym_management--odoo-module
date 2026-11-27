from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestGymCoach(TransactionCase):

    def test_create_coach_with_default_values(self):
        coach = self.env['gym.coach'].create({
            'name': 'Gym Coach Test',
            'specialization': 'Strength Training',
        })

        self.assertTrue(coach.active)
        self.assertEqual(coach.specialization, 'Strength Training')
        self.assertTrue(coach.hire_date)

    def test_coach_group_can_read_but_not_manage_coach_records(self):
        coach_record = self.env['gym.coach'].create({
            'name': 'Read-only Coach',
        })
        coach_user = self.env['res.users'].sudo().with_context(
            no_reset_password=True
        ).create({
            'name': 'Gym Coach User',
            'login': 'gym.coach.user',
            'group_ids': [(6, 0, self.env.ref(
                'gym_management.group_gym_coach'
            ).ids)],
        })
        coach_model = self.env['gym.coach'].with_user(coach_user)

        self.assertEqual(
            coach_model.browse(coach_record.id).name,
            'Read-only Coach',
        )
        with self.assertRaises(AccessError):
            coach_model.create({'name': 'Unauthorized Coach'})
        with self.assertRaises(AccessError):
            coach_model.browse(coach_record.id).write({'phone': '555-0300'})
