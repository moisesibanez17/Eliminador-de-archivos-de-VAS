# 🧹 Cleaner Bot - Eliminador de Archivos VAS

Herramienta automatizada para limpiar archivos, carpetas, aplicaciones y registros del sistema relacionados con VAS (Vehicle Diagnostic System).

## 📋 Descripción

Cleaner Bot es una aplicación de Windows diseñada para eliminar de forma completa y segura todos los componentes relacionados con el sistema de diagnóstico VAS, incluyendo:

- 🗑️ Carpetas y archivos del sistema
- 📦 Aplicaciones instaladas
- 🔧 Entradas del registro de Windows
- 🧩 Dependencias y controladores

## ✨ Características

- **Interfaz de menú interactiva** - Navegación fácil y clara
- **Operaciones selectivas** - Elige qué limpiar (aplicaciones, registros, carpetas o todo)
- **Reportes detallados** - Visualiza qué se realizó con éxito y qué falló
- **Múltiples métodos de desinstalación** - Usa Winget, registro de Windows y WMI
- **Detección automática** - Encuentra aplicaciones aunque no estén listadas exactamente
- **Modo silencioso** - Intenta desinstalar sin ventanas de confirmación

## 🚀 Uso

### Requisitos

- Windows 10/11
- Permisos de Administrador

### Ejecución

1. **Descarga el ejecutable** desde la carpeta `dist/cleaner_bot.exe`
2. **Clic derecho** sobre el archivo
3. Selecciona **"Ejecutar como administrador"**
4. Usa el menú para seleccionar la operación deseada:
   - `1` - Borrar aplicaciones
   - `2` - Borrar registros
   - `3` - Borrar carpetas
   - `4` - Borrar todo
   - `5` - Salir

### Desde el código fuente

```bash
# Instalar dependencias (si es necesario)
pip install pyinstaller

# Ejecutar el script
python cleaner_bot.py
```

## ⚙️ Configuración

El archivo `cleaner_bot.py` contiene listas configurables al inicio:

```python
# Carpetas a eliminar
FOLDERS_TO_DELETE = [...]

# Archivos a eliminar
FILES_TO_DELETE = [...]

# Aplicaciones a desinstalar
APPS_TO_UNINSTALL = [...]

# Registros a borrar
REGISTRY_KEYS_TO_DELETE = [...]
```

Edita estas listas según tus necesidades específicas.

## 🛠️ Compilar el Ejecutable

Para crear tu propio ejecutable:

```bash
pyinstaller --onefile --name cleaner_bot cleaner_bot.py
```

El ejecutable se generará en la carpeta `dist/`.

## ⚠️ Advertencias

- **Usa esta herramienta bajo tu propio riesgo**
- Siempre ejecuta como **Administrador** para máxima efectividad
- Se recomienda crear un **punto de restauración** antes de usar
- Revisa la configuración antes de ejecutar la opción "Borrar todo"
- Algunos cambios pueden requerir reiniciar el sistema

## 📊 Componentes que Elimina

### Aplicaciones
- Offboard Diagnostic Information System Service
- VW-MCD ODX-Converter y MCD-Kernel
- VW D-PDU API
- VAS 6356 ODIS 2023
- VAS 6154 Driver Package
- Device API gRPC Server
- VAS 6558 - 6558A ODIS 2020

### Carpetas
- Archivos en Program Files (DITEST, SOFTING, Volkswagen, etc.)
- Archivos en ProgramData (D-PDU API, VW_MCD_OS, etc.)

### Registros
- Claves de HKEY_LOCAL_MACHINE relacionadas con:
  - D-PDU API
  - I+ME ACTIA GmbH
  - Volkswagen
  - VWMCD
  - SOFTING
  - DiTEST

## 🤝 Contribuir

Las contribuciones son bienvenidas. Por favor:

1. Haz fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto es de código abierto y está disponible para uso libre.

## 👤 Autor

**Moisés Ibañez**
- GitHub: [@moisesibanez17](https://github.com/moisesibanez17)

## 🙏 Agradecimientos

- Comunidad de técnicos automotrices
- Usuarios que reportan bugs y mejoras

---

**Nota:** Esta herramienta está diseñada específicamente para limpiar instalaciones de VAS. No nos hacemos responsables por el mal uso o pérdida de datos.
