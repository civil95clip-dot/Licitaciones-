# Licitaciones: app instalable

Contenido: index.html (app), manifest.webmanifest + icons/ (nombre e icono en el móvil), sw.js (funciona sin conexión),
data.json (datos), state/ + scripts/ (actualización), .github/workflows/actualizar.yml (GitHub la actualiza cada hora).

Publicación en GitHub Pages:
1. Crea un repositorio público llamado "licitaciones".
2. Sube todo el contenido de esta carpeta (también la carpeta oculta .github).
3. Settings > Pages > Deploy from a branch > main / (root) > Save.
4. Settings > Actions > General > Workflow permissions > Read and write permissions > Save.
5. Actions > "Actualizar datos" > Run workflow (prueba).
6. Abre https://TU-USUARIO.github.io/licitaciones/ en el móvil y añádela a la pantalla de inicio.
