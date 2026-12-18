import json
import subprocess
import sys
from pathlib import Path

import pytest

HOOKS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOOKS))
import datos_personales  # noqa: E402


def evento(contenido, ruta="app/tickets.py"):
    return {"tool_input": {"file_path": ruta, "content": contenido}}


@pytest.mark.parametrize("linea", [
    'log.info("ticket creado nombre=%s", ticket["nombre"])',
    'logger.warning("contacto: %s", datos["contacto"])',
    'logging.info(f"reporta {nombre}")',
    'print(ticket["contacto"])',
    'log.debug("Nombre: %s", t["Nombre"])',
])
def test_niega_logs_con_datos_personales(linea):
    assert datos_personales.decidir(evento(linea))[0] == "deny"


@pytest.mark.parametrize("linea", [
    'log.info("ticket creado id=%s cliente=%s", t["id"], t["cliente"])',
    'nombre = datos["nombre"]',
    'log.info("ticket creado")  # sin nombre ni contacto',
    'CAMPOS = ("cliente", "nombre", "contacto")',
])
def test_deja_pasar_lo_demas(linea):
    assert datos_personales.decidir(evento(linea))[0] == "allow"


def test_no_mira_archivos_que_no_son_python():
    assert datos_personales.decidir(evento('print(nombre)', ruta="docs/notas.md"))[0] == "allow"


def test_mira_ediciones_con_new_string():
    ev = {"tool_input": {"path": "C:\\repo\\app\\x.py", "old_string": "a", "new_string": "print(nombre)"}}
    assert datos_personales.decidir(ev)[0] == "deny"


def test_hook_por_stdin_falla_cerrado_con_json_roto():
    resultado = subprocess.run([sys.executable, str(HOOKS / "datos_personales.py")], input="{roto",
                               capture_output=True, text=True)
    assert json.loads(resultado.stdout)["permission"] == "deny"


def test_gate_sobre_el_repo(tmp_path):
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "ok.py").write_text('log.info("id=%s", t["id"])\n', encoding="utf-8")
    ok = subprocess.run([sys.executable, str(HOOKS / "datos_personales.py"), "--repo"], cwd=tmp_path,
                        capture_output=True, text=True)
    assert ok.returncode == 0
    (tmp_path / "app" / "mal.py").write_text('log.info("n=%s", t["nombre"])\n', encoding="utf-8")
    mal = subprocess.run([sys.executable, str(HOOKS / "datos_personales.py"), "--repo"], cwd=tmp_path,
                         capture_output=True, text=True)
    assert mal.returncode == 1 and "app/mal.py" in mal.stdout
