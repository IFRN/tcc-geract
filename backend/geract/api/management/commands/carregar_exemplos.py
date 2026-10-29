from pathlib import Path

import yaml
from django.core.management.base import BaseCommand

from geract.api.conversao import criar_caso
from geract.api.models import CasoDeUso

# gabarito/ fica na raiz do repositório: backend/geract/api/management/commands/ -> 5 níveis acima.
GABARITO = Path(__file__).resolve().parents[5] / "gabarito"


class Command(BaseCommand):
    help = "Carrega os cinco cenários do gabarito como casos de uso de exemplo. Pula os que já existem."

    def handle(self, *args, **options):
        for arquivo in sorted(GABARITO.glob("*.yaml")):
            with arquivo.open(encoding="utf-8") as f:
                caso = yaml.safe_load(f)["caso_de_uso"]
            if CasoDeUso.objects.filter(codigo=caso["codigo"]).exists():
                self.stdout.write(f"{caso['codigo']} já existe, pulado.")
                continue
            criar_caso(caso)
            self.stdout.write(self.style.SUCCESS(f"{caso['codigo']} carregado de {arquivo.name}."))
