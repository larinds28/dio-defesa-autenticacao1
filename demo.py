"""Demonstra uma política de bloqueio com resultados de login simulados."""

class PoliticaDeLogin:
    def __init__(self):
        self.falhas = {}
        self.bloqueado_ate = {}

    def registrar(self, conta, instante, credencial_valida):
        if instante < self.bloqueado_ate.get(conta, 0):
            return "bloqueado"
        if credencial_valida:
            self.falhas.pop(conta, None)
            return "aceito"

        falhas_recentes = [
            falha for falha in self.falhas.get(conta, [])
            if instante - falha < 60
        ]
        falhas_recentes.append(instante)
        self.falhas[conta] = falhas_recentes

        if len(falhas_recentes) == 3:
            self.bloqueado_ate[conta] = instante + 30
            self.falhas.pop(conta)
        return "recusado"


def main():
    politica = PoliticaDeLogin()
    casos = [
        ("conta-a", 0, False, "recusado"),
        ("conta-a", 1, False, "recusado"),
        ("conta-a", 2, False, "recusado"),
        ("conta-a", 3, True, "bloqueado"),
        ("conta-b", 4, True, "aceito"),
        ("conta-a", 32, True, "aceito"),
    ]
    for conta, instante, credencial_valida, esperado in casos:
        resultado = politica.registrar(conta, instante, credencial_valida)
        if resultado != esperado:
            raise AssertionError(f"{conta}: esperado {esperado}, obtido {resultado}")
        print(f"t={instante:02}s {conta}: {resultado} (esperado: {esperado})")

    print(f"{len(casos)} verificações passaram.")


if __name__ == "__main__":
    main()
