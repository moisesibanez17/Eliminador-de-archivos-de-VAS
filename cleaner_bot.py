import os
import shutil
import subprocess
import sys
import ctypes
import winreg

# --- CONFIGURACIÓN MAESTRA ---
# Edita estas listas con los elementos que deseas eliminar automáticamente.

# 1. CARPETAS A BORRAR (Rutas completas)
FOLDERS_TO_DELETE = [
    r"C:\Program Files (x86)\DITEST",
    r"C:\Program Files (x86)\I+ME ACTIA GMBH",
    r"C:\Program Files (x86)\SOFTING",
    r"C:\Program Files (x86)\Volkswagen",
    r"C:\ProgramData\D-PDU API",
    r"C:\ProgramData\I+ME ACTIA GMBH",
    r"C:\ProgramData\SOFTING",
    r"C:\ProgramData\Volkswagen",
    r"C:\ProgramData\OS",
    r"C:\ProgramData\VW D-PDU API_OS",
    r"C:\ProgramData\VW_MCD_OS",
    r"C:\ProgramData\DITEST",
    r"C:\ProgramData\Diag_SetupLogs",
    r"C:\ProgramData\ODIS_SetupLogs",
    r"C:\Program Files\OS",
    r"C:\Program Files\VW_MCD_OS",
    r"C:\Program Files\VW_PDUAPI_OS",
    r"C:\Program Files\Ofboard Diagnostic Information System Servcies"
]

# 2. ARCHIVOS A BORRAR (Rutas completas)
FILES_TO_DELETE = [
]

# 3. APLICACIONES A DESINSTALAR (Nombres parciales o exactos)
APPS_TO_UNINSTALL = [
    "Offboard Diagnostic Information System Service",
    "Uninstaller VW-MCD ODX-Converter vw-mcd_os",
    "Uninstaller VW-MCD MCD-Kernel vw-mcd_os",
    "VW D-PDI API(VW_D_PDU_API_OS)",
    "Paquete de controladore de Windows",
    "VAS 6356 ODIS 2023",
    "VAS 6154 Driver Package 2.0.12.10",
    "Device API gRPC Server",
    "VAS 6558 - 6558A ODIS 2020",
]

# 4. REGISTROS A BORRAR (Claves del Registro de Windows)
# Formatos: HKCU (HKEY_CURRENT_USER), HKLM (HKEY_LOCAL_MACHINE), etc.
REGISTRY_KEYS_TO_DELETE = [
    r"HKEY_LOCAL_MACHINE\SOFTWARE\D-PDU API",
    r"HKEY_LOCAL_MACHINE\SOFTWARE\I+ME ACTIA GmbH",
    r"HKEY_LOCAL_MACHINE\SOFTWARE\Volkswagen",
    r"HKEY_LOCAL_MACHINE\SOFTWARE\VWMCD",
    r"HKEY_LOCAL_MACHINE\SOFTWARE\Wow6432Node\SOFTING",
    r"HKEY_LOCAL_MACHINE\SOFTWARE\Wow6432Node\DiTEST",
    r"HKEY_LOCAL_MACHINE\SOFTWARE\Wow6432Node\I+ME ACTIA GmbH",
    r"HKEY_LOCAL_MACHINE\SOFTWARE\Wow6432Node\D-PDU API",
    r"HKEY_LOCAL_MACHINE\SOFTWARE\Wow6432Node\VWMCD",
    r"HKEY_LOCAL_MACHINE\SOFTWARE\Wow6432Node\Volkswagen"
]
# -----------------------------

def is_admin():
    """Comprueba si el script se está ejecutando con permisos de administrador."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def delete_file(filepath):
    """Borra un archivo específico."""
    if os.path.exists(filepath):
        try:
            os.remove(filepath)
            print(f"[OK] Archivo eliminado: {filepath}")
        except Exception as e:
            print(f"[ERROR] No se pudo eliminar el archivo: {e}")
    else:
        print(f"[INFO] El archivo no existe: {filepath}")

def delete_folder(folderpath):
    """Borra una carpeta y todo su contenido."""
    if os.path.exists(folderpath):
        try:
            shutil.rmtree(folderpath)
            print(f"[OK] Carpeta eliminada: {folderpath}")
        except Exception as e:
            print(f"[ERROR] No se pudo eliminar la carpeta: {e}")
    else:
        print(f"[INFO] La carpeta no existe: {folderpath}")

def list_apps():
    """Lista las aplicaciones instaladas detectables por Win32_Product."""
    print("Listando aplicaciones (esto puede tardar unos segundos)...")
    # Usando PowerShell para obtener aplicaciones instaladas
    cmd = 'powershell "Get-WmiObject -Class Win32_Product | Select-Object -Property Name"'
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
        print(result.stdout)
    except Exception as e:
        print(f"[ERROR] Al listar aplicaciones: {e}")

def uninstall_with_winget(app_name):
    """Intenta desinstalar usando Winget (Gestor de paquetes de Windows)."""
    print(f"[WINGET] Buscando '{app_name}'...")
    # --silent intenta hacerlo sin interacción
    # --accept-source-agreements es necesario para la primera ejecución
    cmd = f'winget uninstall --name "{app_name}" --silent --accept-source-agreements --accept-package-agreements'
    try:
        # Usamos shell=True para que encuentre el comando winget
        result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
        if result.returncode == 0:
            print(f"[OK] Desinstalado correctamente con Winget.")
            return True
        else:
            # Winget retorna error si no encuentra el paquete o falla
            # print(f"[DEBUG] Winget output: {result.stdout} {result.stderr}")
            return False
    except Exception:
        return False

def get_uninstall_string_from_registry(app_name_fragment):
    """Busca en el registro de Windows la cadena de desinstalación."""
    roots = [winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER]
    subkeys = [
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
        r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
    ]
    
    for root in roots:
        for subkey_path in subkeys:
            try:
                with winreg.OpenKey(root, subkey_path) as key:
                    for i in range(0, winreg.QueryInfoKey(key)[0]):
                        try:
                            sub_key_name = winreg.EnumKey(key, i)
                            with winreg.OpenKey(key, sub_key_name) as sub_key:
                                try:
                                    display_name = winreg.QueryValueEx(sub_key, "DisplayName")[0]
                                    if app_name_fragment.lower() in display_name.lower():
                                        # Intentamos obtener UninstallString, si no existe, QuietUninstallString
                                        try:
                                            uninstall_string = winreg.QueryValueEx(sub_key, "QuietUninstallString")[0]
                                            return display_name, uninstall_string, True # Es silencioso nativo
                                        except FileNotFoundError:
                                            uninstall_string = winreg.QueryValueEx(sub_key, "UninstallString")[0]
                                            return display_name, uninstall_string, False
                                except FileNotFoundError:
                                    pass
                        except OSError:
                            continue
            except OSError:
                continue
    return None, None, False

def uninstall_with_registry(app_name):
    """Busca la cadena de desinstalación en el registro y trata de forzarla."""
    print(f"[REGISTRO] Buscando en el Registro de Windows...")
    real_name, uninstall_cmd, is_quiet = get_uninstall_string_from_registry(app_name)
    
    if uninstall_cmd:
        print(f"Encontrado: {real_name}")
        
        final_cmd = uninstall_cmd
        # Si no es silencioso nativo, intentamos inyectar flags
        if not is_quiet:
            lower_cmd = uninstall_cmd.lower()
            
            if "msiexec" in lower_cmd:
                # Transformar msiexec /i {GUID} -> msiexec /x {GUID} /qn
                final_cmd = final_cmd.replace("/I", "/x").replace("/i", "/x")
                if "/qn" not in final_cmd and "/quiet" not in final_cmd:
                    final_cmd += " /qn"
            else:
                # Para ejecutables (.exe), probamos flags comunes si no tienen
                if not any(x in lower_cmd for x in ["/s", "/silent", "/verysilent", "/q"]):
                    final_cmd += " /S" # Flag común (NSIS)
                    # Nota: Algunos usan /VERYSILENT (Inno Setup)
        
        print(f"Ejecutando comando: {final_cmd}")
        try:
            subprocess.run(final_cmd, shell=True)
            print("[OK] Comando ejecutado (Verifica si se abrió alguna ventana o si desapareció).")
            return True
        except Exception as e:
            print(f"[ERROR] Falló la ejecución: {e}")
    return False

def uninstall_app(app_name):
    """Intenta desinstalar una aplicación usando múltiples métodos."""
    print(f"\n--- Procesando desinstalación de: {app_name} ---")
    
    # MÉTODOS EN ORDEN DE EFICACIA PARA "FORZAR"
    
    # 1. Winget (Moderno, soporta --silent nativo)
    if uninstall_with_winget(app_name):
        return

    # 2. Registro (Busca el comando real y trata de añadir /qn o /S)
    if uninstall_with_registry(app_name):
        return

    # 3. PowerShell Win32_Product (Lento, pero funciona bien para MSIs antiguos)
    print(f"[WMI] Intentando método clásico (lento)...")
    ps_script = f"""
    $app = Get-WmiObject -Class Win32_Product | Where-Object {{ $_.Name -like '*{app_name}*' }}
    if ($app) {{
        Write-Output "Encontrado: $($app.Name). Desinstalando..."
        $app.Uninstall()
    }} else {{
        Write-Output "No encontrado con WMI."
    }}
    """
    try:
        result = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True)
        print(result.stdout.strip())
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Falló WMI: {e}")

def delete_registry_key(key_path):
    """Borra una clave del registro usando el comando 'reg delete'."""
    print(f"Intentando borrar clave de registro: {key_path}")
    # /f fuerza el borrado sin confirmar
    cmd = f'reg delete "{key_path}" /f'
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
        if result.returncode == 0:
            print(f"[OK] Clave eliminada: {key_path}")
        else:
            # A veces falla si la clave no existe
            if "ERROR: The system was unable to find the specified registry key or value" in result.stderr:
                 print(f"[INFO] La clave no existe: {key_path}")
            else:
                print(f"[ERROR] No se pudo borrar la clave. Salida: {result.stderr.strip()} {result.stdout.strip()}")
    except Exception as e:
        print(f"[ERROR] Excepción al borrar registro: {e}")

def delete_apps():
    """Desinstala las aplicaciones configuradas."""
    results = {"exitosas": [], "fallidas": []}
    
    if APPS_TO_UNINSTALL:
        print("\n=== DESINSTALANDO APLICACIONES ===\n")
        for app_name in APPS_TO_UNINSTALL:
            print(f"Procesando: {app_name}")
            try:
                uninstall_app(app_name)
                results["exitosas"].append(app_name)
            except Exception as e:
                print(f"[ERROR] Fallo al desinstalar: {e}")
                results["fallidas"].append(app_name)
            print("-" * 60)
    else:
        print("[INFO] No hay aplicaciones configuradas para desinstalar.")
    
    return results

def delete_registries():
    """Borra las claves de registro configuradas."""
    results = {"exitosas": [], "fallidas": []}
    
    if REGISTRY_KEYS_TO_DELETE:
        print("\n=== BORRANDO REGISTROS ===\n")
        for reg_key in REGISTRY_KEYS_TO_DELETE:
            try:
                # Verificamos el resultado revisando el mensaje de salida
                before_msg = f"Intentando borrar clave de registro: {reg_key}"
                delete_registry_key(reg_key)
                results["exitosas"].append(reg_key)
            except Exception as e:
                print(f"[ERROR] Fallo al borrar registro: {e}")
                results["fallidas"].append(reg_key)
    else:
        print("[INFO] No hay registros configurados para borrar.")
    
    return results

def delete_folders_only():
    """Borra las carpetas configuradas."""
    results = {"exitosas": [], "fallidas": []}
    
    if FOLDERS_TO_DELETE:
        print("\n=== BORRANDO CARPETAS ===\n")
        for folder_path in FOLDERS_TO_DELETE:
            if os.path.exists(folder_path):
                try:
                    delete_folder(folder_path)
                    results["exitosas"].append(folder_path)
                except Exception as e:
                    print(f"[ERROR] Fallo al borrar carpeta: {e}")
                    results["fallidas"].append(folder_path)
            else:
                print(f"[INFO] La carpeta no existe: {folder_path}")
    else:
        print("[INFO] No hay carpetas configuradas para borrar.")
    
    # Borrar archivos si hay configurados
    if FILES_TO_DELETE:
        print("\n--- Borrando Archivos ---")
        for file_path in FILES_TO_DELETE:
            if os.path.exists(file_path):
                try:
                    delete_file(file_path)
                    results["exitosas"].append(file_path)
                except Exception as e:
                    print(f"[ERROR] Fallo al borrar archivo: {e}")
                    results["fallidas"].append(file_path)
    
    return results

def delete_all():
    """Ejecuta todas las tareas de limpieza."""
    print("\n" + "="*60)
    print("=== LIMPIEZA COMPLETA - TODOS LOS ELEMENTOS ===")
    print("="*60 + "\n")
    
    all_results = {
        "aplicaciones": {"exitosas": [], "fallidas": []},
        "registros": {"exitosas": [], "fallidas": []},
        "carpetas": {"exitosas": [], "fallidas": []}
    }
    
    # 1. Desinstalar aplicaciones
    all_results["aplicaciones"] = delete_apps()
    
    # 2. Borrar registros
    all_results["registros"] = delete_registries()
    
    # 3. Borrar carpetas
    all_results["carpetas"] = delete_folders_only()
    
    return all_results

def show_results(results, operation_name):
    """Muestra un resumen de los resultados de una operación."""
    print("\n" + "="*60)
    print(f"=== RESUMEN DE: {operation_name.upper()} ===")
    print("="*60)
    
    if isinstance(results, dict):
        if "exitosas" in results and "fallidas" in results:
            # Es un solo resultado
            total = len(results["exitosas"]) + len(results["fallidas"])
            print(f"\nTotal procesado: {total}")
            print(f"✓ Exitosas: {len(results['exitosas'])}")
            print(f"✗ Fallidas: {len(results['fallidas'])}")
            
            if results["exitosas"]:
                print("\n--- Elementos procesados exitosamente ---")
                for item in results["exitosas"][:5]:  # Mostrar máximo 5
                    print(f"  ✓ {item}")
                if len(results["exitosas"]) > 5:
                    print(f"  ... y {len(results['exitosas']) - 5} más")
            
            if results["fallidas"]:
                print("\n--- Elementos que fallaron ---")
                for item in results["fallidas"][:5]:
                    print(f"  ✗ {item}")
                if len(results["fallidas"]) > 5:
                    print(f"  ... y {len(results['fallidas']) - 5} más")
        else:
            # Son múltiples resultados (delete_all)
            for key, value in results.items():
                print(f"\n{key.upper()}:")
                print(f"  ✓ Exitosas: {len(value['exitosas'])}")
                print(f"  ✗ Fallidas: {len(value['fallidas'])}")
    
    print("\n" + "="*60)
    print("\nPresiona cualquier tecla para continuar...")
    input()

def clear_screen():
    """Limpia la pantalla de la consola."""
    os.system('cls' if os.name == 'nt' else 'clear')

def show_menu():
    """Muestra el menú principal."""
    clear_screen()
    print("="*60)
    print(" "*15 + "CLEANER BOT - MENU PRINCIPAL")
    print("="*60)
    print("\n1. Borrar aplicaciones")
    print("2. Borrar registros")
    print("3. Borrar carpetas")
    print("4. Borrar todo")
    print("5. Salir")
    print("\n" + "="*60)
    return input("\nSelecciona una opción (1-5): ").strip()

def main():
    if not is_admin():
        print("------------------------------------------------------------------")
        print("[ADVERTENCIA] NO TIENES PERMISOS DE ADMINISTRADOR")
        print("Es probable que no puedas borrar registros, archivos del sistema o desinstalar apps.")
        print("Por favor, ejecuta este script como Administrador.")
        print("------------------------------------------------------------------")
        input("Presiona Enter para continuar de todos modos (o Ctrl+C para salir)...")

    while True:
        option = show_menu()
        
        if option == "1":
            clear_screen()
            results = delete_apps()
            show_results(results, "Borrar Aplicaciones")
            
        elif option == "2":
            clear_screen()
            results = delete_registries()
            show_results(results, "Borrar Registros")
            
        elif option == "3":
            clear_screen()
            results = delete_folders_only()
            show_results(results, "Borrar Carpetas")
            
        elif option == "4":
            clear_screen()
            results = delete_all()
            show_results(results, "Limpieza Completa")
            
        elif option == "5":
            clear_screen()
            print("\n¡Hasta luego!\n")
            break
            
        else:
            print("\n[ERROR] Opción no válida. Presiona cualquier tecla para continuar...")
            input()

if __name__ == "__main__":
    main()
