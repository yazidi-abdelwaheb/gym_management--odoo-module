from odoo import fields, models , api
from odoo.exceptions import ValidationError
import re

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


    @api.constrains('email')
    def _check_email(self):
        for member in self:
            if member.email:
                pattern = r'^[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}$'

                if not re.match(pattern, member.email):
                    raise ValidationError(
                        "Please enter a valid email address."
                    )

    _user_id_unique = models.Constraint(
        'UNIQUE(user_id)',
        'An Odoo user can only be linked to one gym member.'
    )
