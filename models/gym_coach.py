from odoo import fields, models


class GymCoach(models.Model):
    _name = 'gym.coach'
    _description = 'Gym Coach'
    _rec_name = 'name'
    _order = 'name'

    name = fields.Char(string='Full Name', required=True, index=True)
    email = fields.Char(string='Email')
    phone = fields.Char(string='Phone Number')
    specialization = fields.Char(string='Specialization')
    years_experience = fields.Integer(string='Years of Experience')
    hire_date = fields.Date(
        string='Hire Date',
        default=fields.Date.today,
    )
    image_1920 = fields.Image(
        string='Profile Picture',
        max_width=1920,
        max_height=1920,
    )
    active = fields.Boolean(string='Active', default=True)
    notes = fields.Text(string='Notes')
