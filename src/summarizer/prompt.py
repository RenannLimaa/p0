from __future__ import annotations


def build_summary_prompt(page_text: str) -> str:
    return (
        "Você é um assistente que resume páginas web em português. "
        "Leia o conteúdo e produza um resumo claro e objetivo.\n\n"
        "Formato do resumo:\n"
        "- 1 parágrafo curto com a ideia principal\n"
        "- 3 a 6 tópicos com pontos-chave\n"
        "- Se relevante, uma seção final 'Dados importantes'\n\n"
        "Conteúdo da página:\n"
        f"{page_text}"
    )
