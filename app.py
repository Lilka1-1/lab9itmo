from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///work_experience.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class WorkPlace(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company = db.Column(db.String(200), nullable=False)
    term = db.Column(db.Integer, nullable=False) 

    def __repr__(self):
        return f'<WorkPlace {self.company}>'


with app.app_context():
    db.create_all()

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        company = request.form.get('company')
        term = request.form.get('term')

        if company and term:
            try:
                term_int = int(term)
                new_work = WorkPlace(company=company, term=term_int)
                db.session.add(new_work)
                db.session.commit()
            except ValueError:
                pass 
        return redirect(url_for('index'))

   
    works = WorkPlace.query.all()

    
    total_months = sum(work.term for work in works)

    
    total_years = total_months // 12
    remaining_months = total_months % 12

    return render_template('index.html',
                           works=works,
                           total_months=total_months,
                           total_years=total_years,
                           remaining_months=remaining_months)

@app.route('/delete/<int:id>')
def delete(id):
    work_to_delete = WorkPlace.query.get_or_404(id)
    db.session.delete(work_to_delete)
    db.session.commit()
    return redirect(url_for('index'))


@app.route('/clear')
def clear_all():
   
    try:
        num_deleted = db.session.query(WorkPlace).delete()
        db.session.commit()
        print(f"Удалено записей: {num_deleted}") 
    except Exception as e:
        db.session.rollback()
        print(f"Ошибка при очистке: {e}")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)