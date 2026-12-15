#!/bin/bash
# Alpha Omega Ultimate IA - Instalação e execução rápida

echo "🔹 Iniciando instalação e execução do Alpha Omega Ultimate IA..."

# 1. Criar venv
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Ambiente virtual criado."
fi

# 2. Ativar venv
source venv/bin/activate

# 3. Atualizar pip
pip install --upgrade pip

# 4. Instalar dependências
pip install -r requirements.txt

# 5. Criar .env se não existir
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "⚠️  Copie sua chave OPENAI_API_KEY e configure GOOGLE_CREDENTIALS_FILE no arquivo .env"
fi

# 6. Rodar Streamlit
echo "🚀 Rodando Alpha Omega Ultimate IA..."
streamlit run alpha_ui.py
