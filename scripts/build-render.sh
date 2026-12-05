#!/bin/sh
set -eu
prefix="$PWD/.render-liboqs"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
git clone --depth 1 --branch 0.16.0 https://github.com/open-quantum-safe/liboqs.git "$build/source"
cmake -S "$build/source" -B "$build/build" -DBUILD_SHARED_LIBS=ON \
  -DOQS_MINIMAL_BUILD="KEM_ml_kem_512;KEM_ml_kem_768;KEM_ml_kem_1024;SIG_ml_dsa_44;SIG_ml_dsa_65;SIG_ml_dsa_87" \
  -DCMAKE_INSTALL_PREFIX="$prefix"
cmake --build "$build/build" --parallel 2
cmake --install "$build/build"
pip install -r requirements.txt
OQS_INSTALL_PATH="$prefix" LD_LIBRARY_PATH="$prefix/lib:$prefix/lib64" \
  DYLD_LIBRARY_PATH="$prefix/lib" DJANGO_SETTINGS_MODULE=config.settings python -c 'import django; django.setup(); import oqs; from core.api import KEMS, SIGNATURES; assert oqs.oqs_version() == "0.16.0"; assert set(oqs.get_enabled_sig_mechanisms()) == set(SIGNATURES); assert set(oqs.get_enabled_kem_mechanisms()) == set(KEMS)'
python manage.py collectstatic --noinput
