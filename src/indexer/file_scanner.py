"""
Scanner de arquivos para varredura recursiva de pastas.
"""
import os
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Callable, Optional


class FileScanner:
    """Varre pastas recursivamente e coleta informações de arquivos."""

    def __init__(self, pasta_raiz: str, ignorar_ocultos: bool = True):
        """
        Inicializa o scanner.

        Args:
            pasta_raiz: Caminho da pasta raiz para varrer
            ignorar_ocultos: Se True, ignora arquivos/pastas que começam com .
        """
        self.pasta_raiz = os.path.abspath(pasta_raiz)
        self.ignorar_ocultos = ignorar_ocultos

        if not os.path.exists(self.pasta_raiz):
            raise ValueError(f"Pasta não existe: {self.pasta_raiz}")

        if not os.path.isdir(self.pasta_raiz):
            raise ValueError(f"Caminho não é uma pasta: {self.pasta_raiz}")

    def varrer(self, callback: Optional[Callable] = None) -> List[Dict]:
        """
        Varre recursivamente a pasta raiz.

        Args:
            callback: Função chamada para cada arquivo encontrado (para progresso)

        Returns:
            Lista de dicionários com informações dos arquivos
        """
        arquivos = []

        for root, dirs, files in os.walk(self.pasta_raiz):
            # Filtrar pastas ocultas se necessário
            if self.ignorar_ocultos:
                dirs[:] = [d for d in dirs if not d.startswith('.')]
                files = [f for f in files if not f.startswith('.')]

            for filename in files:
                file_path = os.path.join(root, filename)

                try:
                    info = self._coletar_info_arquivo(file_path)
                    arquivos.append(info)

                    if callback:
                        callback(info)

                except (PermissionError, OSError) as e:
                    # Ignorar arquivos sem permissão ou com erro
                    continue

        return arquivos

    def _coletar_info_arquivo(self, file_path: str) -> Dict:
        """
        Coleta informações completas de um arquivo.

        Args:
            file_path: Caminho completo do arquivo

        Returns:
            Dicionário com informações do arquivo
        """
        # Informações básicas
        nome_arquivo = os.path.basename(file_path)
        pasta_pai = os.path.dirname(file_path)

        # Hierarquia de pastas (da raiz até o arquivo)
        caminho_relativo = os.path.relpath(file_path, self.pasta_raiz)
        hierarquia = Path(caminho_relativo).parts[:-1]  # Excluir o nome do arquivo

        # Metadados do filesystem
        stat = os.stat(file_path)
        tamanho_bytes = stat.st_size
        data_modificacao = datetime.fromtimestamp(stat.st_mtime)

        # Tipo de arquivo
        _, ext = os.path.splitext(file_path.lower())
        tipo_arquivo = ext[1:] if ext else 'sem_extensao'  # Remover o ponto

        # Verificar se é imagem
        extensoes_imagem = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.svg'}
        eh_imagem = ext in extensoes_imagem

        # Hash do conteúdo (apenas para arquivos pequenos < 10MB)
        hash_conteudo = None
        if tamanho_bytes < 10 * 1024 * 1024:  # 10MB
            hash_conteudo = self._calcular_hash(file_path)

        return {
            'caminho_completo': file_path,
            'caminho_relativo': caminho_relativo,
            'nome_arquivo': nome_arquivo,
            'pasta_pai': pasta_pai,
            'hierarquia_pastas': list(hierarquia),
            'tamanho_bytes': tamanho_bytes,
            'data_modificacao': data_modificacao,
            'tipo_arquivo': tipo_arquivo,
            'eh_imagem': eh_imagem,
            'hash_conteudo': hash_conteudo
        }

    def _calcular_hash(self, file_path: str) -> str:
        """Calcula hash SHA256 do arquivo."""
        try:
            sha256 = hashlib.sha256()
            with open(file_path, 'rb') as f:
                while chunk := f.read(8192):
                    sha256.update(chunk)
            return sha256.hexdigest()
        except:
            return None

    def contar_arquivos(self) -> int:
        """Conta total de arquivos sem indexar (mais rápido)."""
        total = 0
        for root, dirs, files in os.walk(self.pasta_raiz):
            if self.ignorar_ocultos:
                dirs[:] = [d for d in dirs if not d.startswith('.')]
                files = [f for f in files if not f.startswith('.')]
            total += len(files)
        return total

    def obter_estatisticas_previas(self) -> Dict:
        """Retorna estatísticas rápidas antes da indexação completa."""
        total_arquivos = self.contar_arquivos()

        return {
            'pasta_raiz': self.pasta_raiz,
            'total_arquivos_estimado': total_arquivos,
            'pasta_existe': os.path.exists(self.pasta_raiz)
        }
