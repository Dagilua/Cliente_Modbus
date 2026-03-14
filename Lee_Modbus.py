import tkinter as tk
from tkinter import messagebox, scrolledtext
from pyModbusTCP.client import ModbusClient
from pyModbusTCP import utils

class ModbusApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Modbus TCP - 32 Bits")
        self.root.resizable(False, False)
        self.root.geometry("450x550")

        self.client = None

        # --- Interface Gráfica (UI) ---
        
        # IP do Servidor
        tk.Label(root, text="IP do Servidor:", font=('Arial', 10, 'bold')).place(x=20, y=10)
        self.ent_ip = tk.Entry(root, width=14, justify="center")
        self.ent_ip.insert(0, "10.0.1.74")
        self.ent_ip.place(x=20, y=35)

        # Porta
        tk.Label(root, text="Porta:", font=('Arial', 10, 'bold')).place(x=180, y=10)
        self.ent_port = tk.Entry(root, width=8, justify="center")
        self.ent_port.insert(0, "502")
        self.ent_port.place(x=180, y=35)

        # Unit ID
        tk.Label(root, text="Unit ID (Slave):", font=('Arial', 9, 'italic')).place(x=280, y=10)
        self.ent_unit_id = tk.Entry(root, width=10, justify="center")
        self.ent_unit_id.insert(0, "1")
        self.ent_unit_id.place(x=280, y=35)

        # Seção de Endereços (Início e Fim)
        tk.Label(root, text="Início:", font=('Arial', 9)).place(x=20, y=75)
        self.ent_adrss_start = tk.Entry(root, width=8)
        self.ent_adrss_start.insert(0, "4")
        self.ent_adrss_start.place(x=65, y=75)

        tk.Label(root, text="Fim:", font=('Arial', 9)).place(x=20, y=115)
        self.ent_adrss_end = tk.Entry(root, width=8)
        self.ent_adrss_end.insert(0, "10")
        self.ent_adrss_end.place(x=65, y=115)

        # Botão Conectar
        self.btn_conectar = tk.Button(root, text="Conectar", command=self.conectar_modbus, bg="lightblue", width=15)
        self.btn_conectar.place(x=180, y=75)

        # Área de exibição
        tk.Label(root, text="Monitor Modbus 32-bits:", font=('Arial', 10, 'bold')).place(x=20, y=160)
        self.txt_resultado = scrolledtext.ScrolledText(root, width=50, height=20)
        self.txt_resultado.place(x=20, y=185, width=410, height=320)

        # Botão Ler
        self.btn_ler = tk.Button(root, text="Ler Registradores", command=self.ler_registros_32bits, bg="lightgreen", width=15, height=1)
        self.btn_ler.place(x=180, y=130)

        # Assinatura
        self.ass = tk.Label(root, text="D.Novaes", font=('Arial', 10, 'bold'))
        self.ass.place(x=360, y=520)

    def conectar_modbus(self):
        try:
            ip = self.ent_ip.get()
            porta = int(self.ent_port.get())
            unit_id = int(self.ent_unit_id.get())
            
            self.client = ModbusClient(host=ip, port=porta, unit_id=unit_id, auto_open=True)
            
            if self.client.open():
                messagebox.showinfo("Sucesso", f"Conectado ao ID {unit_id}!")
                self.btn_conectar.config(bg="lightgreen", text=f"Conectado (ID {unit_id})")
            else:
                messagebox.showerror("Erro", "Não foi possível conectar.")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha na configuração: {e}")

    def ler_registros_32bits(self):
        if not self.client or not self.client.is_open:
            messagebox.showwarning("Aviso", "Conecte-se primeiro!")
            return
        
        try:
            start = int(self.ent_adrss_start.get())
            end = int(self.ent_adrss_end.get())
            
            if end < start:
                messagebox.showerror("Erro", "O endereço final deve ser maior que o inicial.")
                return

            quantidade_regs = (end - start) + 1
            
            if quantidade_regs % 2 != 0:
                quantidade_regs += 1 

            regs_16bit = self.client.read_holding_registers(start, quantidade_regs)
            
            if regs_16bit:
                valores_32 = utils.word_list_to_long(regs_16bit)
                
                self.txt_resultado.delete(1.0, tk.END)
                for i, val in enumerate(valores_32):
                    addr_atual = start + (i * 2)
                    valor_dividido = val / 100.0
                    if addr_atual <= end:
                        self.txt_resultado.insert(tk.END, f"Endereço {addr_atual}: {valor_dividido:.2f}\n")
            else:            
                messagebox.showerror("Erro", "Falha na leitura. Verifique o Unit ID e os endereços.")
        except ValueError:
            messagebox.showerror("Erro", "Insira valores numéricos válidos nos endereços.")

if __name__ == "__main__":
    root = tk.Tk()
    app = ModbusApp(root)
    root.mainloop()