
{
    'name': 'Gym Management',
    'summary': 'Manage gym members, coaches, and class sessions',
    'description': """
        Manage gym members, coaches, and scheduled class sessions with
        capacity and attendance tracking.
    """,

    'author': 'Abdelwaheb Yazidi',
    'website': 'https://github.com/yazidi-abdelwaheb',

    'category': 'Services',
    'version': '20.0.1.0.0',
    'license': 'LGPL-3',

    'depends': [
        'base',
        
    ],

    'data': [
        'security/groups.xml',
        'security/ir.access.csv',
        'views/gym_member_views.xml',
        'views/gym_coach_views.xml',
        'views/gym_session_views.xml',
        'views/gym_menus.xml',
        'views/templates.xml',
    ],

    

    'demo': [
        'demo/demo.xml',
    ],

    'application': True,
    'installable': True,
}
