"""Настройки аккаунта."""
from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, SubmitField
from wtforms.validators import DataRequired, Length, InputRequired, NumberRange


class AccountForm(FlaskForm):
    username = StringField("Имя", validators=[DataRequired(), Length(min=2, max=80)])
    work_hours_per_day = FloatField("Рабочих часов в день", validators=[InputRequired(), NumberRange(min=0.5, max=16)])
    submit = SubmitField("Сохранить")
