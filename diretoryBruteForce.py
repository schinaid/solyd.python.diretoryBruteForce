import sys
import requests
import argparse
from concurrent.futures import ThreadPoolExecutor

class DirectoryScanner:
    '''
    Classe para realizar brute force de diretórios e arquivos em servidores web.
    Permite customização de threads, extensões e cabeçalhos.
    '''

    def __init__(self, target_url, wordlist_path, extensions=None, threads=5):
        '''
        Inicializa a classe com as configurações base.

        Help: Configura o alvo, a wordlist e a concorrência.
        Parametros:
            - target_url (str): URL base (ex: http://alvo.com)
            - wordlist_path (str): Caminho para o arquivo de dicionário.
            - extensions (list): Lista de extensões para testar (ex: ['php', 'html']).
            - threads (int): Número de requisições simultâneas.
        Saida: None
        '''
        self.target_url = target_url.rstrip('/')
        self.wordlist_path = wordlist_path
        self.extensions = extensions if extensions else []
        self.threads = threads
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

    def _request(self, path):
        '''
        Método interno para realizar a requisição HTTP.

        Help: Gerencia o envio do GET e filtra os status codes interessantes.
        Parametros:
            - path (str): O diretório ou arquivo a ser testado.
        Saida: None (Imprime no console se encontrar algo).
        Tipo Entrada: path (str)
        Tipo Saida: None
        '''
        url = f"{self.target_url}/{path}"
        try:
            response = requests.get(url, headers=self.headers, timeout=5, allow_redirects=False)
            
            # Filtramos 404. Códigos 200, 301, 302 e 403 costumam ser interessantes em pentest.
            if response.status_code != 404:
                print(f"[+] {response.status_code} | {url}")
        
        except requests.exceptions.RequestException:
            pass
        except KeyboardInterrupt:
            sys.exit(0)

    def generate_tasks(self):
        '''
        Gera a lista de caminhos a serem testados combinando wordlist e extensões.

        Help: Lê a wordlist e cria variações com as extensões fornecidas.
        Parametros: None
        Saida: generator: Uma lista de strings com os caminhos.
        Tipo Saida: Generator[str]
        '''
        try:
            with open(self.wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    word = line.strip()
                    if not word: continue
                    
                    yield word
                    for ext in self.extensions:
                        yield f"{word}.{ext.strip('.')}"
        except FileNotFoundError:
            print(f"[-] Erro: Arquivo {self.wordlist_path} não encontrado.")
            sys.exit(1)

    def run(self):
        '''
        Inicia a execução do brute force usando threads.

        Help: Orquestra o pool de threads para processar os itens da wordlist.
        Parametros: None
        Saida: None
        '''
        print(f"[*] Iniciando scan em: {self.target_url}")
        print(f"[*] Threads: {self.threads} | Extensões: {self.extensions}\n" + "-"*50)

        tasks = self.generate_tasks()
        
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            try:
                executor.map(self._request, tasks)
            except KeyboardInterrupt:
                print("\n[!] Interrompido pelo usuário. Saindo...")
                executor.shutdown(wait=False)
                sys.exit(0)

def main():
    '''
    Ponto de entrada do script para captura de argumentos via CLI.
    '''
    parser = argparse.ArgumentParser(description="Directory Brute Force Tool")
    parser.add_argument("-u", "--url", help="URL do alvo (ex: http://teste.com)", required=True)
    parser.add_argument("-w", "--wordlist", help="Caminho da wordlist", required=True)
    parser.add_argument("-e", "--ext", help="Extensões separadas por vírgula (ex: php,txt)", default="")
    parser.add_argument("-t", "--threads", help="Número de threads (padrão: 10)", type=int, default=10)

    args = parser.parse_args()

    # Tratamento de extensões
    ext_list = args.ext.split(',') if args.ext else []

    scanner = DirectoryScanner(
        target_url=args.url,
        wordlist_path=args.wordlist,
        extensions=ext_list,
        threads=args.threads
    )
    
    scanner.run()

if __name__ == "__main__":
    main()
