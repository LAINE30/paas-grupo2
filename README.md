# PaaS local con Dokku

Plataforma como servicio (PaaS) en red local para desplegar aplicaciones web con un `git push`.

**Escuela Politécnica Nacional** · Facultad de Ingeniería en Sistemas · Ciencias de la Computación
**Asignatura:** Cloud Computing · **Proyecto 2** · **Grupo 2**

> **Estado:** en desarrollo. La aplicación y su configuración están en el repositorio; la instalación del servidor y las pruebas de aceptación están pendientes.

## Contenido

- [Problema y objetivo](#problema-y-objetivo)
- [Arquitectura](#arquitectura)
- [Tecnologías y requisitos](#tecnologías-y-requisitos)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Ejecución local](#ejecución-local)
- [Instalación del servidor](#instalación-del-servidor)
- [Despliegue](#despliegue)
- [Operación](#operación)
- [Pruebas de aceptación](#pruebas-de-aceptación)
- [Seguridad](#seguridad)
- [Flujo de trabajo del equipo](#flujo-de-trabajo-del-equipo)
- [Referencias](#referencias)

## Problema y objetivo

Un equipo de desarrollo necesita publicar y actualizar aplicaciones web sin administrar manualmente el sistema operativo, el runtime ni las dependencias de cada despliegue.

**Objetivo:** implementar una PaaS local que permita desplegar una aplicación mediante un flujo estandarizado y administrar versiones, variables de entorno, logs y persistencia.

## Arquitectura

```mermaid
flowchart LR
    DEV[Desarrollador] -- "git push (SSH 22)" --> DOKKU[Dokku]
    USER[Navegador en la LAN] -- "HTTP 80" --> NGINX[Nginx]
    subgraph HOST[Ubuntu Server 24.04 + UFW]
        DOKKU --> DOCKER[Docker Engine]
        DOCKER --> APP[Contenedor Flask :5000]
        NGINX --> APP
        APP --> DB[(SQLite persistente)]
    end
```

## Tecnologías y requisitos

| Capa | Tecnología |
| --- | --- |
| Sistema operativo | Ubuntu Server 24.04 LTS |
| Contenedores | Docker Engine |
| Plataforma | Dokku v0.38.34 |
| Aplicación | Python 3.12, Flask 3.1.3, Gunicorn 27.0.1 |
| Datos | SQLite |

**Servidor:** CPU de 4 núcleos, 8 GB de RAM como mínimo (16 GB recomendado), 60 GB libres y acceso a la LAN.

## Estructura del repositorio

```text
.
├── app.py              # Contador de visitas (Flask)
├── requirements.txt    # Dependencias
├── Dockerfile          # Imagen de la aplicación
├── docs/               # Informe, presentación y diagramas
└── evidencias/         # Capturas y salidas de comandos
```

### Configuración de la aplicación

| Variable | Descripción | Valor por defecto |
| --- | --- | --- |
| `MENSAJE` | Título que muestra la página | `Hola PaaS` |
| `DATA_DIR` | Carpeta de la base de datos | `/app/storage` |

## Ejecución local

En Windows (PowerShell), desde la raíz del repositorio:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:DATA_DIR="."
.venv\Scripts\python -m flask --app app run
```

Abrir <http://127.0.0.1:5000>.

## Instalación del servidor

Valores de ejemplo, que se deben reemplazar por los reales: servidor `192.168.1.50`, red `192.168.1.0/24`, dominio `paas.lan`.

**1. Base y firewall**

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y openssh-server ufw git
sudo ufw allow from 192.168.1.0/24 to any port 22 proto tcp
sudo ufw allow from 192.168.1.0/24 to any port 80 proto tcp
sudo ufw enable
```

**2. Docker Engine:** configurar el repositorio apt según la [guía oficial](https://docs.docker.com/engine/install/ubuntu/) y luego:

```bash
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

**3. Dokku**

```bash
wget -NP . https://dokku.com/install/v0.38.34/bootstrap.sh
sudo DOKKU_TAG=v0.38.34 bash bootstrap.sh
sudo dokku domains:set-global paas.lan
```

**4. Clave de despliegue:** copiar al servidor solo la clave **pública** (`.pub`) de cada desarrollador y registrarla:

```bash
cat dev.pub | sudo dokku ssh-keys:add dev
```

**5. Nombre local:** en cada cliente, agregar al archivo `hosts`:

```text
192.168.1.50  paas.lan notas.paas.lan
```

## Despliegue

**En el servidor**

```bash
sudo dokku apps:create notas
sudo dokku storage:ensure-directory --chown root notas
sudo dokku storage:mount notas /var/lib/dokku/data/storage/notas:/app/storage
sudo dokku config:set notas MENSAJE="Entorno de pruebas"
```

**En el cliente**

```bash
git remote add dokku dokku@paas.lan:notas
git push dokku main
```

**En el servidor, tras el primer despliegue**

```bash
sudo dokku ports:set notas http:80:5000
```

La aplicación queda en `http://notas.paas.lan`.

## Operación

| Tarea | Comando |
| --- | --- |
| Ver logs (servidor) | `sudo dokku logs notas -t` |
| Ver puertos (servidor) | `sudo dokku ports:report notas` |
| Publicar nueva versión (cliente) | `git push dokku main` |
| Volver a un commit anterior (cliente) | `git push --force dokku <hash>:main` |
| Reconstruir (servidor) | `sudo dokku ps:rebuild notas` |
| Eliminar una app (servidor) | `sudo dokku apps:destroy <app>` |

El `push --force` al remoto `dokku` es un método de rollback usado por la comunidad. No usarlo contra `origin`.

## Pruebas de aceptación

| ID | Prueba | Resultado esperado | Estado |
| --- | --- | --- | --- |
| P-01 | Instalación | Docker, Nginx y Dokku activos | Pendiente |
| P-02 | Acceso | Usuario autorizado despliega y accede desde la LAN | Pendiente |
| P-03 | Función central | Actualización y rollback correctos | Pendiente |
| P-04 | Seguridad | Clave no registrada rechazada | Pendiente |
| P-05 | Recuperación | Datos intactos tras reiniciar | Pendiente |

## Seguridad

- Puertos 22 y 80 accesibles solo desde la LAN; no exponer el servidor a Internet.
- Los puertos publicados por Docker pueden saltarse las reglas de UFW; no publicar contenedores manualmente.
- No subir contraseñas, claves privadas, tokens ni archivos `.env`.
- Usar únicamente datos ficticios.

**Limitaciones:** un solo servidor, sin alta disponibilidad y tráfico HTTP sin cifrar.

## Flujo de trabajo del equipo

```bash
git pull
git add .
git commit -m "tipo: descripcion del cambio"
git push
```

### Integrantes

| Integrante | Rol |
| --- | --- |
| Mateo Coronado | Por asignar |
| Belén Raura | Por asignar |
| Ivonne Ayala | Por asignar |
| David Morales | Por asignar |

## Referencias

- [Instalación de Dokku](https://dokku.com/docs/getting-started/installation/)
- [Docker Engine en Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- [Almacenamiento persistente en Dokku](https://dokku.com/docs/advanced-usage/persistent-storage/)
- [Gestión de puertos en Dokku](https://dokku.com/docs/networking/port-management/)
- [Rollback en Dokku (blog de la comunidad)](https://blog.akbal.dev/how-to-roll-back-a-dokku-deployment)
