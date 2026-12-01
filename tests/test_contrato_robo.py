"""Contrato entre o formulário e o robô (Capítulo 6).

Se um destes testes falhar, o robô vai quebrar: mude os dois juntos e
atualize docs/formulario.md.
"""
import pytest

from blocklist.config import ConfigError
from blocklist.porteiro import Desfecho, Resultado
from blocklist.webapp.app import create_app

IDS_DO_FORMULARIO = ["form-validacao", "cpf", "btn-validar"]
IDS_DO_RESULTADO = ["resultado", "resultado-status", "resultado-motivo", "link-nova-consulta"]


def _html_do_formulario():
    return create_app().test_client().get("/").get_data(as_text=True)


def _html_depois_de_validar(validador):
    cliente = create_app(validador).test_client()
    return cliente.post("/validar", data={"cpf": "x"}).get_data(as_text=True)


@pytest.mark.parametrize("id_do_elemento", IDS_DO_FORMULARIO)
def test_formulario_expoe_o_id(id_do_elemento):
    assert f'id="{id_do_elemento}"' in _html_do_formulario()


def test_formulario_envia_o_campo_cpf_por_post_para_validar():
    html = _html_do_formulario()
    assert 'action="/validar"' in html
    assert 'method="post"' in html
    assert 'name="cpf"' in html


@pytest.mark.parametrize("id_do_elemento", IDS_DO_RESULTADO)
def test_pagina_de_decisao_expoe_o_id(id_do_elemento):
    html = _html_depois_de_validar(
        lambda cpf: Resultado("52998224725", Desfecho.APROVADO, "ok")
    )
    assert f'id="{id_do_elemento}"' in html


@pytest.mark.parametrize("id_do_elemento", IDS_DO_RESULTADO)
def test_pagina_de_falha_expoe_o_id(id_do_elemento):
    def falha(cpf):
        raise ConfigError("faltou configuração")

    assert f'id="{id_do_elemento}"' in _html_depois_de_validar(falha)


@pytest.mark.parametrize(
    "desfecho, status",
    [
        (Desfecho.APROVADO, "APROVADO"),
        (Desfecho.BLOQUEIO_EMPRESA, "REPROVADO"),
        (Desfecho.CPF_INVALIDO, "INVALIDO"),
    ],
)
def test_o_texto_de_resultado_status_e_o_proprio_status(desfecho, status):
    html = _html_depois_de_validar(lambda cpf: Resultado("52998224725", desfecho, "m"))
    assert f'<h2 id="resultado-status">{status}</h2>' in html