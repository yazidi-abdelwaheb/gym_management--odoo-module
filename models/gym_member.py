
from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re


class GymMember(models.Model):

    _name = 'gym.member'
    _description = 'Gym Member'
    _rec_name = 'name'
    _order = 'registration_date desc'

    # PERSONAL INFORMATION

    name = fields.Char(
        string='Full Name',
        required=True,
        index=True
    )

    birthdate = fields.Date(
        string='Date of Birth'
    )

    gender = fields.Selection(
        [
            ('male', 'Male'),
            ('female', 'Female'),
        ],
        string='Gender'
    )

    phone = fields.Char(string='Phone Number')

    email = fields.Char(string='Email')

    # ADDRESS

    street = fields.Char(string='Street')
    city = fields.Char(string='City')

    # GYM INFORMATION

    registration_date = fields.Date(
        string='Registration Date',
        default=fields.Date.today,
        required=True
    )

    image_1920 = fields.Image(
        string='Profile Picture',
        max_width=1920,
        max_height=1920
    )

    active = fields.Boolean(
        string='Active',
        default=True
    )

    notes = fields.Text(string='Notes')

    user_id = fields.Many2one(
        'res.users',
        string='Linked Odoo User',
        ondelete='set null',
        index=True
    )

    # COMPUTED FIELD

    age = fields.Integer(
        string='Age',
        compute='_compute_age'
    )

    @api.depends('birthdate')
    def _compute_age(self):
        today = fields.Date.today()

        for member in self:
            if member.birthdate:
                member.age = (
                    today.year - member.birthdate.year
                    - (
                        (today.month, today.day)
                        < (member.birthdate.month, member.birthdate.day)
                    )
                )
            else:
                member.age = 0

    # VALIDATIONS

    @api.constrains('birthdate')
    def _check_birthdate(self):
        for member in self:
            if member.birthdate and member.birthdate > fields.Date.today():
                raise ValidationError(
                    "The date of birth cannot be in the future."
                )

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
