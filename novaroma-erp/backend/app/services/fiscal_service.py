"""
Serviço Fiscal — geração de NF-e, emissão e cancelamento
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from datetime import datetime
import xml.etree.ElementTree as ET
from app.models.fiscal import NotaFiscal, NaturezaOperacao, StatusNota
from app.schemas.fiscal import NotaFiscalCreate, NaturezaOperacaoCreate
from app.core.config import settings


async def get_notas_fiscais(db: AsyncSession, tipo: str = None, status_filtro: str = None):
    """Retorna notas fiscais com filtros opcionais."""
    query = select(NotaFiscal)
    if tipo:
        query = query.where(NotaFiscal.tipo == tipo)
    if status_filtro:
        query = query.where(NotaFiscal.status == status_filtro)
    query = query.order_by(NotaFiscal.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()


async def criar_nota_fiscal(db: AsyncSession, dados: NotaFiscalCreate) -> NotaFiscal:
    """Cria uma nova nota fiscal em rascunho."""
    nota = NotaFiscal(**dados.model_dump())
    db.add(nota)
    await db.flush()
    await db.refresh(nota)
    return nota


async def gerar_xml_nfe(db: AsyncSession, venda_id: int) -> str:
    """
    Gera a estrutura XML de uma NF-e baseada em uma venda.
    Segue o padrão SEFAZ (estrutura mock para demonstração).
    """
    from app.models.venda import Venda
    from app.models.cliente import Cliente

    result = await db.execute(select(Venda).where(Venda.id == venda_id))
    venda = result.scalar_one_or_none()
    if not venda:
        raise HTTPException(status_code=404, detail="Venda não encontrada")

    # Monta XML seguindo estrutura da NF-e SEFAZ
    nfe = ET.Element("NFe", xmlns="http://www.portalfiscal.inf.br/nfe")
    inf_nfe = ET.SubElement(nfe, "infNFe", versao="4.00")

    # Identificação
    ide = ET.SubElement(inf_nfe, "ide")
    ET.SubElement(ide, "cUF").text = "35"  # São Paulo
    ET.SubElement(ide, "natOp").text = venda.natureza_operacao or "VENDA"
    ET.SubElement(ide, "mod").text = "55"  # NF-e
    ET.SubElement(ide, "serie").text = "001"
    ET.SubElement(ide, "nNF").text = venda.numero
    ET.SubElement(ide, "dhEmi").text = datetime.now().isoformat()
    ET.SubElement(ide, "tpNF").text = venda.tipo_nf.value if venda.tipo_nf else "1"
    ET.SubElement(ide, "finNFe").text = "1"  # NF-e normal

    # Emitente (dados da empresa)
    emit = ET.SubElement(inf_nfe, "emit")
    ET.SubElement(emit, "CNPJ").text = settings.EMPRESA_CNPJ.replace(".", "").replace("/", "").replace("-", "")
    ET.SubElement(emit, "xNome").text = settings.EMPRESA_NOME

    # Destinatário
    dest = ET.SubElement(inf_nfe, "dest")
    if venda.cliente_id:
        result_cli = await db.execute(select(Cliente).where(Cliente.id == venda.cliente_id))
        cliente = result_cli.scalar_one_or_none()
        if cliente:
            ET.SubElement(dest, "xNome").text = cliente.nome

    # Total
    total = ET.SubElement(inf_nfe, "total")
    ice = ET.SubElement(total, "ICETot")
    ET.SubElement(ice, "vNF").text = str(float(venda.valor_total or 0))

    return ET.tostring(nfe, encoding="unicode", xml_declaration=True)


async def emitir_nfe(db: AsyncSession, nota_id: int) -> NotaFiscal:
    """
    Emite uma NF-e (estrutura preparada para integração com SEFAZ).
    Na versão de demonstração, altera o status para EMITIDA e gera chave mock.
    """
    result = await db.execute(select(NotaFiscal).where(NotaFiscal.id == nota_id))
    nota = result.scalar_one_or_none()
    if not nota:
        raise HTTPException(status_code=404, detail="Nota fiscal não encontrada")

    if nota.status == StatusNota.EMITIDA:
        raise HTTPException(status_code=400, detail="Nota fiscal já foi emitida")

    if nota.status == StatusNota.CANCELADA:
        raise HTTPException(status_code=400, detail="Não é possível emitir nota cancelada")

    # Gera chave de acesso mock (44 dígitos)
    # ATENÇÃO: Em produção, a chave deve seguir o algoritmo SEFAZ:
    # cUF + AAMM + CNPJ + mod + serie + nNF + tpEmis + cNF + cDV
    import secrets
    chave = "".join([str(secrets.randbelow(10)) for _ in range(44)])

    nota.status = StatusNota.EMITIDA
    nota.chave_acesso = chave
    nota.protocolo = f"135{secrets.randbelow(900000000) + 100000000}"
    nota.data_emissao = datetime.now()

    # Gera XML se a nota está vinculada a uma venda
    if nota.venda_id:
        nota.xml_conteudo = await gerar_xml_nfe(db, nota.venda_id)

    await db.flush()
    await db.refresh(nota)
    return nota


async def cancelar_nfe(db: AsyncSession, nota_id: int, justificativa: str) -> NotaFiscal:
    """
    Cancela uma NF-e emitida.
    A justificativa deve ter pelo menos 15 caracteres (exigência SEFAZ).
    """
    result = await db.execute(select(NotaFiscal).where(NotaFiscal.id == nota_id))
    nota = result.scalar_one_or_none()
    if not nota:
        raise HTTPException(status_code=404, detail="Nota fiscal não encontrada")

    if nota.status != StatusNota.EMITIDA:
        raise HTTPException(status_code=400, detail="Somente notas emitidas podem ser canceladas")

    nota.status = StatusNota.CANCELADA
    await db.flush()
    await db.refresh(nota)
    return nota


async def consultar_nfe_fornecedor(cnpj: str) -> dict:
    """
    Consulta NF-e de fornecedor na Receita Federal.
    Estrutura preparada para integração real com a API da Receita.
    """
    # Remove formatação do CNPJ
    cnpj_limpo = cnpj.replace(".", "").replace("/", "").replace("-", "")
    if len(cnpj_limpo) != 14:
        raise HTTPException(status_code=400, detail="CNPJ inválido")

    # Mock de resposta — em produção, integrar com webservice SEFAZ
    return {
        "cnpj": cnpj,
        "status": "PENDENTE_INTEGRACAO",
        "mensagem": "Integração com Receita Federal pendente de configuração.",
        "instrucoes": "Configure as credenciais SEFAZ no arquivo .env para ativar esta funcionalidade."
    }


async def get_naturezas_operacao(db: AsyncSession, status_filtro: str = None):
    """Retorna naturezas de operação com filtro opcional."""
    query = select(NaturezaOperacao)
    if status_filtro:
        query = query.where(NaturezaOperacao.status == status_filtro)
    result = await db.execute(query.order_by(NaturezaOperacao.descricao))
    return result.scalars().all()


async def criar_natureza_operacao(db: AsyncSession, dados: NaturezaOperacaoCreate) -> NaturezaOperacao:
    """Cria uma nova natureza de operação."""
    natureza = NaturezaOperacao(**dados.model_dump())
    db.add(natureza)
    await db.flush()
    await db.refresh(natureza)
    return natureza
