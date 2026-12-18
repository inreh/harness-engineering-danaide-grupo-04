"""Hook preToolUse de Cursor (y gate de CI): el nombre y el contacto no van a los logs.

La constitución dice que el nombre y el contacto de quien reporta no se escriben en los logs. Este
hook mira el código que el agente está por escribir y niega la escritura si una línea que loguea
(log., logger., logging., print) menciona nombre o contacto.

Dos modos:
- Hook: recibe el evento de Cursor como JSON por stdin y responde JSON por stdout. Va con
  failClosed: true en hooks.json: ante un error propio, niega.
- Gate: `python .cursor/hooks/datos_personales.py --repo` revisa los .py de app/ y sale con 1 si
  encuentra una línea así. Lo corre el workflow de gates, para todos, aunque no usen Cursor.
"""
import json
import re
import sys
from pathlib import Path

LOGUEA = re.compile(r"\b(?:log|logger|logging|print)\b[\w.]*\s*\(")
DATO = re.compile(r"\b(?:nombre|contacto)\b", re.IGNORECASE)
CARPETAS_GATE = ("app",)


def lineas_que_loguean_datos(texto):
    """Devuelve las líneas (número, texto) que loguean nombre o contacto. Ignora comentarios."""
    hallazgos = []
    for numero, linea in enumerate(texto.splitlines(), start=1):
        codigo = linea.split("#", 1)[0]
        if LOGUEA.search(codigo) and DATO.search(codigo):
            hallazgos.append((numero, linea.strip()))
    return hallazgos


def textos_del_evento(evento):
    """Junta el contenido que el agente quiere escribir, sin depender del nombre exacto del campo."""
    textos = []

    def recorrer(valor, clave=""):
        if isinstance(valor, dict):
            for k, v in valor.items():
                recorrer(v, k)
        elif isinstance(valor, list):
            for v in valor:
                recorrer(v, clave)
        elif isinstance(valor, str) and "path" not in clave.lower() and clave.lower() not in ("file", "target"):
            textos.append(valor)

    recorrer(evento.get("tool_input", evento))
    return textos


def ruta_del_evento(evento):
    entrada = evento.get("tool_input", evento)
    if isinstance(entrada, dict):
        for clave, valor in entrada.items():
            if isinstance(valor, str) and ("path" in clave.lower() or clave.lower() in ("file", "target")):
                return valor.replace("\\", "/")
    return ""


def decidir(evento):
    """Devuelve (permiso, motivo). Separada de main para poder testearla."""
    ruta = ruta_del_evento(evento)
    if ruta and not ruta.endswith(".py"):
        return "allow", ""
    for texto in textos_del_evento(evento):
        hallazgos = lineas_que_loguean_datos(texto)
        if hallazgos:
            return "deny", hallazgos[0][1]
    return "allow", ""


def responder(permiso, usuario="", agente=""):
    salida = {"permission": permiso}
    if usuario:
        salida["user_message"] = usuario
    if agente:
        salida["agent_message"] = agente
    print(json.dumps(salida, ensure_ascii=False))
    sys.exit(0)


def modo_hook():
    evento = json.loads(sys.stdin.read() or "{}")
    permiso, linea = decidir(evento)
    if permiso == "deny":
        responder(
            "deny",
            f"Hook datos_personales: el nombre y el contacto no van a los logs ({linea}).",
            "La constitución prohíbe escribir el nombre y el contacto de quien reporta en los logs. "
            "Logueá el id del ticket en su lugar.",
        )
    responder("allow")


def modo_gate(raiz):
    encontrados = 0
    for carpeta in CARPETAS_GATE:
        for archivo in sorted((raiz / carpeta).rglob("*.py")):
            texto = archivo.read_text(encoding="utf-8", errors="ignore")
            for numero, linea in lineas_que_loguean_datos(texto):
                print(f"::error file={archivo.relative_to(raiz).as_posix()},line={numero}::"
                      f"el nombre o el contacto van a un log: {linea}")
                encontrados += 1
    if encontrados:
        print(f"{encontrados} línea(s) loguean nombre o contacto.")
        return 1
    print("Ningún log con nombre ni contacto en " + ", ".join(CARPETAS_GATE) + ".")
    return 0


if __name__ == "__main__":
    if "--repo" in sys.argv:
        sys.exit(modo_gate(Path.cwd()))
    try:
        modo_hook()
    except SystemExit:
        raise
    except Exception as error:  # falla cerrado
        responder("deny", f"Hook datos_personales: error al evaluar la escritura ({error}).")
