"""Форма проекта."""
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, DateField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, URL

PRIORITIES = [("High", "Высокий"), ("Medium", "Средний"), ("Low", "Низкий")]


class ProjectForm(FlaskForm):
    name = StringField("Название", validators=[DataRequired(), Length(max=120)])
    description = TextAreaField("Описание", validators=[Optional()])
    deadline = DateField("Дедлайн", validators=[Optional()])
    priority = SelectField("Приоритет", choices=PRIORITIES)
    github_url = StringField("URL GitHub", validators=[Optional(), URL(), Length(max=300)])
    submit = SubmitField("Сохранить")
