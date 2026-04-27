# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Smart Offer — optimised single-folder build."""

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('logo', 'logo'),
        ('icon', 'icon'),
    ],
    hiddenimports=[
        'customtkinter',
        'PIL._tkinter_finder',
        'matplotlib.backends.backend_tkagg',
        'openpyxl',
        'chardet',
        'app.core.pipeline',
        'app.core.data_loader',
        'app.core.column_mapper',
        'app.core.data_validator',
        'app.core.feature_engineering',
        'app.core.scoring_engine',
        'app.core.rule_engine',
        'app.core.rating_parser',
        'app.core.explainability_engine',
        'app.core.export_service',
        'app.i18n',
        'app.ui.theme',
        'app.ui.product_labels',
        'app.ui.home_dashboard',
        'app.ui.upload_page',
        'app.ui.data_quality_page',
        'app.ui.batch_recommendation_page',
        'app.ui.customer_advisor_page',
        'app.ui.product_opportunity_page',
        'app.ui.export_center',
        'app.ui.manual_input_page',
        'app.ui.help_page',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Scientific / data science stack not needed
        'scipy', 'sklearn', 'statsmodels', 'sympy',
        # Jupyter / IPython ecosystem
        'IPython', 'ipykernel', 'ipywidgets', 'notebook', 'jupyter',
        'nbconvert', 'nbformat', 'nbclient', 'jupyter_client', 'jupyter_core',
        'traitlets', 'comm', 'jedi',
        # Testing
        'pytest',
        # Visualisation not used by us
        'bokeh', 'plotly', 'panel', 'holoviews', 'hvplot', 'datashader',
        'pyviz_comms', 'param', 'xarray',
        # Qt (we use Tkinter only)
        'PyQt5', 'PyQt6', 'PySide2', 'PySide6', 'qtpy', 'PyQtWebEngine',
        # Heavy ML / distributed
        'torch', 'tensorflow', 'keras', 'theano',
        'dask', 'distributed', 'cloudpickle', 'fsspec',
        # Numba / LLVM — pulled in by Anaconda pandas but never used
        'numba', 'llvmlite',
        # Network / web
        'requests', 'urllib3', 'aiohttp', 'tornado', 'flask', 'django',
        'websocket', 'zmq', 'pyzmq',
        # Databases (not used)
        'sqlalchemy', 'sqlite3', 'psycopg2', 'pymongo',
        # Cloud / AWS
        'boto3', 'botocore', 'aiobotocore', 's3fs',
        # Misc large packages
        'tables', 'h5py', 'lz4', 'pyarrow', 'fastparquet',
        'cryptography', 'bcrypt', 'paramiko',
        'markdown', 'docutils', 'sphinx',
        'cv2', 'skimage',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='SmartOffer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon/smartoffer.ico',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='SmartOffer',
)
