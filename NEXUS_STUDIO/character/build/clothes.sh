cd /home/user/Modverse/NEXUS_STUDIO; set -e
.venv-nx/bin/python character/build/shapes.py; .venv-nx/bin/python character/build/even.py hoodie trousers 2>&1 | grep edge
.venv-bpy/bin/python -u character/build/drape.py hoodie 60 2>&1 | grep -vE "^$|CUEW"; .venv-bpy/bin/python -u character/build/drape.py trousers 50 2>&1 | grep -vE "^$|CUEW"; echo "clothes done"
