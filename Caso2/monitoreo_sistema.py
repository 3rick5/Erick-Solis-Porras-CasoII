# Integrantes: Erick Solis Porras
# Caso de Estudio: Monitoreo y Gestión de Recursos del Sistema en Python

import platform
import psutil
import shutil
import os
import subprocess
import time
from datetime import datetime


CARPETA_REPORTES = "reportes_sistema"


# ---------- 1. Información del sistema operativo y hardware ----------

def obtenerInfoSistema():
    info = {}
    try:
        info["Sistema operativo"] = platform.system()
        info["Versión"] = platform.version()
        info["Arquitectura"] = platform.architecture()[0]
        info["Procesador"] = platform.processor()
    except Exception as error:
        info["Error"] = "No se pudo obtener la información del sistema: " + str(error)
    return info


def mostrarInfoSistema():
    info = obtenerInfoSistema()
    print("\n--- Información del Sistema Operativo y Hardware ---")
    for clave, valor in info.items():
        print(clave + ":", valor)


# ---------- 2. Monitoreo de recursos ----------

def obtenerUsoRecursos():
    recursos = {}
    try:
        recursos["Uso de CPU (%)"] = psutil.cpu_percent(interval=1)
        recursos["Uso de memoria RAM (%)"] = psutil.virtual_memory().percent
        recursos["Uso de disco (%)"] = psutil.disk_usage("/").percent
    except Exception as error:
        recursos["Error"] = "No se pudo obtener el uso de recursos: " + str(error)
    return recursos


def obtenerConexionesRed():
    conexiones = []
    try:
        for conexion in psutil.net_connections():
            direccionLocal = conexion.laddr.ip + ":" + str(conexion.laddr.port) if conexion.laddr else "N/A"
            protocolo = "TCP" if conexion.type == 1 else "UDP"
            conexiones.append({
                "Dirección local": direccionLocal,
                "Estado": conexion.status,
                "Protocolo": protocolo
            })
    except Exception as error:
        conexiones.append({"Error": "No se pudieron obtener las conexiones de red: " + str(error)})
    return conexiones


def obtenerProcesos():
    procesos = []
    try:
        for proceso in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
            info = proceso.info
            procesos.append({
                "Nombre": info["name"],
                "PID": info["pid"],
                "CPU (%)": info["cpu_percent"],
                "Memoria (%)": round(info["memory_percent"], 2)
            })
    except Exception as error:
        procesos.append({"Error": "No se pudieron listar los procesos: " + str(error)})
    return procesos


def mostrarUsoRecursos():
    recursos = obtenerUsoRecursos()
    print("\n--- Uso actual de recursos ---")
    for clave, valor in recursos.items():
        print(clave + ":", valor)

    print("\n--- Conexiones de red activas ---")
    conexiones = obtenerConexionesRed()
    for conexion in conexiones:
        print(conexion)

    print("\n--- Procesos en ejecución ---")
    procesos = obtenerProcesos()
    for proceso in procesos[:15]:
        print(proceso)
    print("(se muestran los primeros 15 procesos)")


# ---------- 3. Información adicional con os ----------

def obtenerInfoOs():
    info = {}
    try:
        info["Directorio actual"] = os.getcwd()
        info["Variables de entorno"] = dict(os.environ)
    except Exception as error:
        info["Error"] = "No se pudo obtener la información de os: " + str(error)
    return info


# ---------- 4. Comandos del sistema operativo con subprocess ----------

def obtenerServiciosYSeguridad():
    resultados = {}
    sistema = platform.system()

    try:
        if sistema == "Windows":
            resultados["Servicios en ejecución"] = subprocess.run(
                ["sc", "query", "state=", "all"], capture_output=True, text=True, timeout=10
            ).stdout
            resultados["Usuarios conectados"] = subprocess.run(
                ["query", "user"], capture_output=True, text=True, timeout=10
            ).stdout
            resultados["Estado del firewall"] = subprocess.run(
                ["netsh", "advfirewall", "show", "allprofiles"], capture_output=True, text=True, timeout=10
            ).stdout
        else:
            resultados["Servicios en ejecución"] = subprocess.run(
                ["ps", "-e"], capture_output=True, text=True, timeout=10
            ).stdout
            resultados["Usuarios conectados"] = subprocess.run(
                ["who"], capture_output=True, text=True, timeout=10
            ).stdout
            resultados["Estado del firewall"] = subprocess.run(
                ["sudo", "-n", "ufw", "status"], capture_output=True, text=True, timeout=10
            ).stdout
    except Exception as error:
        resultados["Error"] = "No se pudieron ejecutar los comandos del sistema: " + str(error)

    return resultados


# ---------- 5. Generación y almacenamiento de reportes ----------

def crearCarpetaReportes():
    if not os.path.exists(CARPETA_REPORTES):
        os.makedirs(CARPETA_REPORTES)


def generarReporte():
    try:
        crearCarpetaReportes()

        marcaTiempo = datetime.now().strftime("%Y_%m_%d_%H_%M")
        nombreArchivo = "reporte_" + marcaTiempo + ".txt"
        rutaArchivo = os.path.join(CARPETA_REPORTES, nombreArchivo)

        infoSistema = obtenerInfoSistema()
        recursos = obtenerUsoRecursos()
        conexiones = obtenerConexionesRed()
        procesos = obtenerProcesos()
        infoOs = obtenerInfoOs()
        seguridad = obtenerServiciosYSeguridad()

        with open(rutaArchivo, "w", encoding="utf-8") as archivo:
            archivo.write("Reporte de monitoreo del sistema\n")
            archivo.write("Fecha y hora: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n")
            archivo.write("=" * 50 + "\n\n")

            archivo.write("--- Información del Sistema Operativo y Hardware ---\n")
            for clave, valor in infoSistema.items():
                archivo.write(clave + ": " + str(valor) + "\n")

            archivo.write("\n--- Uso actual de recursos ---\n")
            for clave, valor in recursos.items():
                archivo.write(clave + ": " + str(valor) + "\n")

            archivo.write("\n--- Conexiones de red activas ---\n")
            for conexion in conexiones:
                archivo.write(str(conexion) + "\n")

            archivo.write("\n--- Procesos en ejecución ---\n")
            for proceso in procesos:
                archivo.write(str(proceso) + "\n")

            archivo.write("\n--- Directorio actual ---\n")
            archivo.write(str(infoOs.get("Directorio actual", "No disponible")) + "\n")

            archivo.write("\n--- Variables de entorno ---\n")
            variables = infoOs.get("Variables de entorno", {})
            for clave, valor in variables.items():
                archivo.write(clave + "=" + str(valor) + "\n")

            archivo.write("\n--- Servicios y seguridad ---\n")
            for clave, valor in seguridad.items():
                archivo.write("\n" + clave + ":\n" + str(valor) + "\n")

        print("Reporte generado correctamente en:", rutaArchivo)

    except Exception as error:
        print("Ocurrió un error al generar el reporte:", error)


# ---------- 6. Monitoreo en tiempo real ----------

def monitorearTiempoReal():
    try:
        intervalo = int(input("Ingrese el intervalo en segundos entre cada lectura: "))
    except ValueError:
        print("Debe ingresar un número entero.")
        return

    print("Monitoreando recursos. Presione Ctrl + C para detener.\n")

    try:
        while True:
            cpu = psutil.cpu_percent(interval=1)
            memoria = psutil.virtual_memory().percent
            disco = psutil.disk_usage("/").percent
            hora = datetime.now().strftime("%H:%M:%S")

            print(hora, "| CPU:", cpu, "% | Memoria:", memoria, "% | Disco:", disco, "%")
            time.sleep(intervalo)

    except KeyboardInterrupt:
        print("\nMonitoreo detenido por el usuario.")
    except Exception as error:
        print("Ocurrió un error durante el monitoreo:", error)


# ---------- Menú principal ----------

def mostrarMenu():
    opcion = ""
    while opcion != "5":
        print("\n===== MENÚ DE MONITOREO DEL SISTEMA =====")
        print("1- Ver información del sistema operativo y hardware")
        print("2- Ver el uso actual de recursos")
        print("3- Generar un reporte completo")
        print("4- Monitorear recursos en tiempo real")
        print("5- Salir")

        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            mostrarInfoSistema()
        elif opcion == "2":
            mostrarUsoRecursos()
        elif opcion == "3":
            generarReporte()
        elif opcion == "4":
            monitorearTiempoReal()
        elif opcion == "5":
            print("Saliendo del programa...")
        else:
            print("Opción inválida, intente de nuevo.")


def main():
    mostrarMenu()


main()
