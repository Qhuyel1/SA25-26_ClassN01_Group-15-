from gym_app import app, db
from flask_admin import Admin
from flask_admin.theme import Bootstrap4Theme
from flask_admin.contrib.sqla import ModelView
from gym_app.models import (
    GymPackage, User, UserRole, Exercise,
    Member, Regulation, Subscription, Invoice
)
from flask_login import current_user

# Image upload
import os
from flask_admin.form import ImageUploadField
from markupsafe import Markup

# ================== ADMIN ==================
admin = Admin(
    app=app,
    name='GYM MANAGEMENT',
    theme=Bootstrap4Theme()
)

# ================== AUTH VIEW ==================
class AuthenticatedView(ModelView):
    def is_accessible(self):
        return current_user.is_authenticated and current_user.role == UserRole.ADMIN


# ================== EXERCISE ADMIN ==================
class ExerciseAdmin(AuthenticatedView):
    column_list = ('name', 'description', 'category', 'image')
    column_labels = {
        'name': 'Exercise Name',
        'description': 'Description',
        'category': 'Muscle Group',
        'image': 'Image'
    }

    # Image upload
    form_extra_fields = {
        'image': ImageUploadField(
            'Exercise Image',
            base_path=os.path.join(app.root_path, 'static/uploads/exercises'),
            relative_path='uploads/exercises/'
        )
    }

    # Display image in table
    def _image_formatter(view, context, model, name):
        if model.image:
            return Markup(
                f'<img src="/static/{model.image}" width="80">'
            )
        return ''

    column_formatters = {
        'image': _image_formatter
    }


# ================== INVOICE ==================
class InvoiceView(AuthenticatedView):
    can_create = False
    column_list = (
        'id',
        'subscription.member.user.full_name',
        'amount',
        'created_date',
        'status'
    )
    column_labels = {
        'subscription.member.user.full_name': 'Member',
        'amount': 'Amount',
        'created_date': 'Created Date',
        'status': 'Status'
    }
    column_filters = ['status']


# ================== SUBSCRIPTION ==================
class SubscriptionView(AuthenticatedView):
    can_create = False
    column_list = (
        'member.user.full_name',
        'package.name',
        'start_date',
        'end_date',
        'status'
    )
    column_labels = {
        'member.user.full_name': 'Member',
        'package.name': 'Package',
        'start_date': 'Start Date',
        'end_date': 'End Date',
        'status': 'Status'
    }


# ================== ADD ADMIN VIEWS ==================
admin.add_view(AuthenticatedView(GymPackage, db.session, name="Membership Plans"))
admin.add_view(AuthenticatedView(User, db.session, name="Users"))
admin.add_view(AuthenticatedView(Member, db.session, name="Member Profiles"))

admin.add_view(ExerciseAdmin(Exercise, db.session, name="Exercises"))

admin.add_view(AuthenticatedView(Regulation, db.session, name="Policies"))
admin.add_view(SubscriptionView(Subscription, db.session, name="Registration History"))
admin.add_view(InvoiceView(Invoice, db.session, name="Invoice Management"))