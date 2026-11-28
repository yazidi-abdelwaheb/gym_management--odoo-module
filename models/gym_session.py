from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


_SESSION_STATE_TRANSITIONS = {
    'draft': {'scheduled', 'cancelled'},
    'scheduled': {'in_progress', 'cancelled'},
    'in_progress': {'done', 'cancelled'},
    'done': set(),
    'cancelled': set(),
}


class GymSession(models.Model):
    _name = 'gym.session'
    _description = 'Gym Class Session'
    _order = 'start_datetime'

    name = fields.Char(string='Session Name', required=True, index=True)
    coach_id = fields.Many2one(
        'gym.coach',
        string='Coach',
        required=True,
        ondelete='restrict',
        index=True,
    )
    start_datetime = fields.Datetime(
        string='Start Date and Time',
        required=True,
        index=True,
    )
    duration_minutes = fields.Integer(
        string='Duration (Minutes)',
        default=60,
        required=True,
    )
    end_datetime = fields.Datetime(
        string='End Date and Time',
        compute='_compute_end_datetime',
        store=True,
    )
    location = fields.Char(string='Location')
    capacity = fields.Integer(string='Capacity', default=10, required=True)
    attendee_ids = fields.One2many(
        'gym.session.attendee',
        'session_id',
        string='Attendees',
    )
    registration_count = fields.Integer(
        string='Registered',
        compute='_compute_attendance_counts',
        store=True,
    )
    present_count = fields.Integer(
        string='Present',
        compute='_compute_attendance_counts',
        store=True,
    )
    absent_count = fields.Integer(
        string='Absent',
        compute='_compute_attendance_counts',
        store=True,
    )
    cancelled_count = fields.Integer(
        string='Cancelled',
        compute='_compute_attendance_counts',
        store=True,
    )
    available_places = fields.Integer(
        string='Available Places',
        compute='_compute_attendance_counts',
        store=True,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('scheduled', 'Scheduled'),
            ('in_progress', 'In Progress'),
            ('done', 'Done'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        required=True,
        index=True,
    )
    notes = fields.Text(string='Notes')

    @api.depends('start_datetime', 'duration_minutes')
    def _compute_end_datetime(self):
        for session in self:
            if session.start_datetime and session.duration_minutes:
                session.end_datetime = (
                    fields.Datetime.to_datetime(session.start_datetime)
                    + timedelta(minutes=session.duration_minutes)
                )
            else:
                session.end_datetime = False

    @api.depends('attendee_ids.status', 'capacity')
    def _compute_attendance_counts(self):
        for session in self:
            attendees = session.attendee_ids
            active_attendees = attendees.filtered(
                lambda attendee: attendee.status != 'cancelled'
            )
            session.registration_count = len(active_attendees)
            session.present_count = len(
                attendees.filtered(lambda attendee: attendee.status == 'present')
            )
            session.absent_count = len(
                attendees.filtered(lambda attendee: attendee.status == 'absent')
            )
            session.cancelled_count = len(
                attendees.filtered(lambda attendee: attendee.status == 'cancelled')
            )
            session.available_places = max(
                session.capacity - session.registration_count,
                0,
            )

    @api.constrains('duration_minutes')
    def _check_duration(self):
        if any(session.duration_minutes <= 0 for session in self):
            raise ValidationError(_("Session duration must be greater than zero."))

    @api.constrains('capacity', 'attendee_ids')
    def _check_capacity(self):
        for session in self:
            if session.capacity <= 0:
                raise ValidationError(_("Session capacity must be greater than zero."))
            if session.registration_count > session.capacity:
                raise ValidationError(
                    _("Session capacity cannot be lower than its active registrations.")
                )

    def write(self, vals):
        target_state = vals.get('state')
        if target_state:
            for session in self:
                if (
                    target_state != session.state
                    and target_state not in _SESSION_STATE_TRANSITIONS[session.state]
                ):
                    raise UserError(_(
                        "A session cannot move from %(current)s to %(target)s.",
                        current=session.state,
                        target=target_state,
                    ))
        return super().write(vals)

    @api.model_create_multi
    def create(self, vals_list):
        if any(vals.get('state', 'draft') != 'draft' for vals in vals_list):
            raise UserError(_("A session must start in Draft."))
        return super().create(vals_list)

    def action_schedule(self):
        return self.write({'state': 'scheduled'})

    def action_start(self):
        return self.write({'state': 'in_progress'})

    def action_finish(self):
        return self.write({'state': 'done'})

    def action_cancel(self):
        return self.write({'state': 'cancelled'})


class GymSessionAttendee(models.Model):
    _name = 'gym.session.attendee'
    _description = 'Gym Session Attendee'
    _order = 'session_id, member_id'

    session_id = fields.Many2one(
        'gym.session',
        string='Session',
        required=True,
        ondelete='cascade',
        index=True,
    )
    member_id = fields.Many2one(
        'gym.member',
        string='Member',
        required=True,
        ondelete='restrict',
        index=True,
    )
    status = fields.Selection(
        [
            ('registered', 'Registered'),
            ('present', 'Present'),
            ('absent', 'Absent'),
            ('cancelled', 'Cancelled'),
        ],
        string='Attendance',
        default='registered',
        required=True,
        index=True,
    )
    registration_datetime = fields.Datetime(
        string='Registration Date',
        default=fields.Datetime.now,
        required=True,
    )
    notes = fields.Char(string='Notes')

    _session_member_unique = models.Constraint(
        'UNIQUE(session_id, member_id)',
        'A member can only be registered once for the same session.',
    )

    @api.constrains('session_id', 'status')
    def _check_session_capacity(self):
        for attendee in self.filtered(lambda record: record.status != 'cancelled'):
            registration_count = self.search_count([
                ('session_id', '=', attendee.session_id.id),
                ('status', '!=', 'cancelled'),
            ])
            if registration_count > attendee.session_id.capacity:
                raise ValidationError(
                    _("This session has reached its capacity.")
                )
