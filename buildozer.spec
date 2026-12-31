name: Build Android APK

on:
  workflow_dispatch:
  push:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-22.04
    timeout-minutes: 120

    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install system dependencies
        run: |
          sudo apt-get update
          sudo apt-get install -y \
            build-essential git libffi-dev libssl-dev libjpeg-dev zlib1g-dev \
            libfreetype6-dev liblcms2-dev libwebp-dev libopenjp2-7-dev \
            libtiff5-dev autoconf libtool pkg-config cmake ninja-build \
            openjdk-17-jdk unzip zip curl

      - name: Install buildozer 1.5.0
        run: |
          python -m pip install --upgrade pip
          pip install buildozer==1.5.0 cython==0.29.36 virtualenv

      - name: Build APK
        run: |
          yes | buildozer android debug

      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: field-visit-apk
          path: bin/*.apk
