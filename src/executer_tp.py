"""Exécute le notebook complété depuis la racine et sauvegarde les sorties."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient
from jupyter_client.kernelspec import find_kernel_specs

root=Path(__file__).resolve().parent.parent
notebook=root/'TP10_complete.ipynb'
(root/'resultats').mkdir(exist_ok=True)
nb=nbformat.read(notebook,as_version=4)
try:
    kernel='tp10' if 'tp10' in find_kernel_specs() else 'python3'
    NotebookClient(nb,timeout=900,kernel_name=kernel,resources={'metadata':{'path':str(root)}}).execute()
finally:
    nbformat.write(nb,notebook)
erreurs=[o for c in nb.cells if c.cell_type=='code' for o in c.outputs if o.output_type=='error']
echecs=[line for c in nb.cells if c.cell_type=='code' for o in c.outputs for line in str(o.get('text','')).splitlines() if '❌' in line]
if erreurs or echecs:
    raise SystemExit(f'{len(erreurs)} erreurs, {len(echecs)} vérifications échouées : {echecs}')
print('Exécution terminée : aucune erreur ni vérification échouée.')
