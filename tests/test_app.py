from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_app_displays_initial_account_setup():
    app = AppTest.from_file(str(APP_PATH), default_timeout=15).run()

    assert not app.exception
    assert any("premier compte gérant" in title.value for title in app.subheader)


def test_manager_can_create_account_and_reach_empty_dashboard():
    app = AppTest.from_file(str(APP_PATH), default_timeout=15).run()
    app.text_input(key="premier_identifiant").set_value("gerant")
    app.text_input(key="premier_mot_de_passe").set_value("MotDePasse#2026")
    app.text_input(key="confirmation_premier_mot_de_passe").set_value(
        "MotDePasse#2026"
    )
    app.form_submit_button[0].click().run()

    assert not app.exception
    app.text_input(key="identifiant_connexion").set_value("gerant")
    app.text_input(key="mot_de_passe_connexion").set_value("MotDePasse#2026")
    app.form_submit_button[0].click().run()

    assert not app.exception
    assert app.metric[0].value == "0"
    assert app.metric[1].value == "0 FCFA"
    assert app.info
