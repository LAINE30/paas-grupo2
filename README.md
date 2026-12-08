# PaaS local con Dokku - Grupo 2

Cloud Computing, Escuela Politécnica Nacional.

Integrantes: Mateo Coronado, Belén Raura, Ivonne Ayala, David Morales.

## Ejecutar en local (Windows PowerShell)

    py -3.12 -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    $env:DATA_DIR="."
    .venv\Scripts\python -m flask --app app run

Abrir http://127.0.0.1:5000

## Carpetas

- docs: informe, presentación y diagramas
- evidencias: capturas y salidas de comandos
