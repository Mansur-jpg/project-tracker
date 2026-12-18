"""Форма задачи."""
from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, DateField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, InputRequired, Optional
from app.forms.project_forms import PRIORITIES

STATUSES = [("Todo", "К выполнению"), ("In Progress", "В работе"), ("Done", "Готово")]


class TaskForm(FlaskForm):
    title = StringField("Название", validators=[DataRequired(), Length(max=160)])
    estimated_hours = FloatField("Плановые часы", validators=[InputRequired(), NumberRange(min=0.1, max=10000)])
    actual_hours = FloatField("Фактические часы", validators=[InputRequired(), NumberRange(min=0, max=10000)])
    priority = SelectField("Приоритет", choices=PRIORITIES)
    status = SelectField("Статус", choices=STATUSES)
    deadline = DateField("Дедлайн", validators=[Optional()])
    submit = SubmitField("Сохранить")
