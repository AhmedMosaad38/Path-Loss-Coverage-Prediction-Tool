import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


def calculate_wavelength(frequency_mhz):
    c = 3e8  
    return c / (frequency_mhz * 1e6)

def dbm_to_watts(dbm):
    return 10 ** ((dbm - 30) / 10)

def watts_to_dbm(watts):
    return 10 * np.log10(watts + 1e-15) + 30


def on_calculate():
    try:
  
        freq_mhz = float(entry_freq.get())
        tx_power_dbm = float(entry_pt.get())
        Gt_dbi = float(entry_gt.get())
        Gr_dbi = float(entry_gr.get())
        ht = float(entry_ht.get())
        hr = float(entry_hr.get())
        sensitivity_dbm = float(entry_sens.get())
        
        d_min = float(entry_dmin.get())
        d_max = float(entry_dmax.get())
        

        test_d = float(entry_test_d.get())

        if d_min <= 0 or test_d <= 0:
            messagebox.showerror("Error", "Distances must be greater than 0")
            return

        Pt = dbm_to_watts(tx_power_dbm)
        Gt = 10**(Gt_dbi/10)
        Gr = 10**(Gr_dbi/10)
        lambda_val = calculate_wavelength(freq_mhz)

 
        d = np.geomspace(d_min, d_max, 1000)

        pr_friis_watts = Pt * Gt * Gr * (lambda_val / (4 * np.pi * d))**2
        pr_friis_dbm = watts_to_dbm(pr_friis_watts)

   
        pr_2ray_watts = Pt * Gt * Gr * (ht**2 * hr**2) / (d**4)
        pr_2ray_dbm = watts_to_dbm(pr_2ray_watts)

   
        idx_friis = np.where(pr_friis_dbm < sensitivity_dbm)[0]
        max_d_friis = d[idx_friis[0]] if len(idx_friis) > 0 else d_max

        idx_2ray = np.where(pr_2ray_dbm < sensitivity_dbm)[0]
        max_d_2ray = d[idx_2ray[0]] if len(idx_2ray) > 0 else d_max

       
        

        p_test_friis_w = Pt * Gt * Gr * (lambda_val / (4 * np.pi * test_d))**2
        p_test_friis_dbm = watts_to_dbm(p_test_friis_w)
        

        p_test_2ray_w = Pt * Gt * Gr * (ht**2 * hr**2) / (test_d**4)
        p_test_2ray_dbm = watts_to_dbm(p_test_2ray_w)


        pl_friis = tx_power_dbm + Gt_dbi + Gr_dbi - p_test_friis_dbm
        pl_2ray  = tx_power_dbm + Gt_dbi + Gr_dbi - p_test_2ray_dbm


        

        lbl_result_friis.config(text=f"Friis Max Distance: {max_d_friis:.2f} m", fg="blue")
        lbl_result_2ray.config(text=f"2-Ray Max Distance: {max_d_2ray:.2f} m", fg="red")
        

        lbl_p_friis.config(text=f"Friis Power: {p_test_friis_dbm:.2f} dBm", fg="blue")
        lbl_p_2ray.config(text=f"2-Ray Power: {p_test_2ray_dbm:.2f} dBm", fg="red")

        
        lbl_pl_friis.config(text=f"Friis Path Loss: {pl_friis:.2f} dB", fg="blue")
        lbl_pl_2ray.config(text=f"2-Ray Path Loss: {pl_2ray:.2f} dB", fg="red")

    
        plot_graph(d, pr_friis_dbm, pr_2ray_dbm, sensitivity_dbm, freq_mhz, tx_power_dbm, max_d_friis, max_d_2ray, d_max)

    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numeric values.")


def plot_graph(d, friis, two_ray, sens, f, pt, max_d_friis, max_d_2ray, d_limit):
    for widget in frame_plot.winfo_children():
        widget.destroy()

    fig = plt.Figure(figsize=(6, 4), dpi=100)
    ax = fig.add_subplot(111)

    ax.semilogx(d, friis, label='Friis Free Space', color='blue', linestyle='--')
    ax.semilogx(d, two_ray, label='2-Ray Ground Refl.', color='red')
    
    ax.axhline(y=sens, color='green', linestyle='-', linewidth=2, label='Sensitivity Threshold')

    if max_d_friis < d_limit:
        ax.axvline(x=max_d_friis, color='blue', linestyle=':', alpha=0.6)
        ax.text(max_d_friis, sens - 10, f'{max_d_friis:.0f}m', color='blue', rotation=90, verticalalignment='top', fontsize=8)

    if max_d_2ray < d_limit:
        ax.axvline(x=max_d_2ray, color='red', linestyle=':', alpha=0.6)
        ax.text(max_d_2ray, sens - 10, f'{max_d_2ray:.0f}m', color='red', rotation=90, verticalalignment='top', fontsize=8)

    ax.set_title(f'Coverage Analysis (Freq={f} MHz)')
    ax.set_xlabel('Distance (m) - Log Scale')
    ax.set_ylabel('Received Power (dBm)')
    ax.set_ylim(sens - 40, pt + 10)
    ax.grid(True, which="both", ls="-", alpha=0.4)
    ax.legend()

    canvas = FigureCanvasTkAgg(fig, master=frame_plot)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)


root = tk.Tk()
root.title("Path Loss & Coverage Tool")
root.geometry("1000x800") 

frame_inputs = ttk.LabelFrame(root, text="Simulation Parameters", padding=10)
frame_inputs.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

def create_entry(parent, label_text, default_val, row):
    ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky="w", pady=5)
    entry = ttk.Entry(parent, width=15)
    entry.insert(0, str(default_val))
    entry.grid(row=row, column=1, padx=5, pady=5)
    return entry


entry_freq = create_entry(frame_inputs, "Frequency (MHz):", 1800, 0)
entry_pt   = create_entry(frame_inputs, "Tx Power (dBm):", 20, 1)
entry_gt   = create_entry(frame_inputs, "Tx Gain (dBi):", 2, 2)
entry_gr   = create_entry(frame_inputs, "Rx Gain (dBi):", 2, 3)
entry_ht   = create_entry(frame_inputs, "Tx Height (m):", 10, 4)
entry_hr   = create_entry(frame_inputs, "Rx Height (m):", 1.5, 5)
entry_sens = create_entry(frame_inputs, "Sensitivity (dBm):", -90, 6)

ttk.Separator(frame_inputs, orient='horizontal').grid(row=7, column=0, columnspan=2, sticky="ew", pady=10)
entry_dmin = create_entry(frame_inputs, "Min Distance (m):", 1, 8)
entry_dmax = create_entry(frame_inputs, "Max Distance (m):", 20000, 9)


ttk.Separator(frame_inputs, orient='horizontal').grid(row=10, column=0, columnspan=2, sticky="ew", pady=10)
ttk.Label(frame_inputs, text="--- Test Point Analysis ---").grid(row=11, column=0, columnspan=2)
entry_test_d = create_entry(frame_inputs, "Test Distance (m):", 500, 12)


btn_calc = ttk.Button(frame_inputs, text="Calculate & Plot", command=on_calculate)
btn_calc.grid(row=13, column=0, columnspan=2, pady=20, sticky="ew")




lbl_result_friis = tk.Label(frame_inputs, text="Friis Max Distance: --", font=("Arial", 9, "bold"))
lbl_result_friis.grid(row=14, column=0, columnspan=2, sticky="w", pady=2)
lbl_result_2ray = tk.Label(frame_inputs, text="2-Ray Max Distance: --", font=("Arial", 9, "bold"))
lbl_result_2ray.grid(row=15, column=0, columnspan=2, sticky="w", pady=2)

ttk.Separator(frame_inputs, orient='horizontal').grid(row=16, column=0, columnspan=2, sticky="ew", pady=5)


lbl_p_friis = tk.Label(frame_inputs, text="Friis Power: -- dBm", font=("Arial", 9, "bold"), fg="blue")
lbl_p_friis.grid(row=17, column=0, columnspan=2, sticky="w", pady=2)
lbl_p_2ray = tk.Label(frame_inputs, text="2-Ray Power: -- dBm", font=("Arial", 9, "bold"), fg="red")
lbl_p_2ray.grid(row=18, column=0, columnspan=2, sticky="w", pady=2)


lbl_pl_friis = tk.Label(frame_inputs, text="Friis Path Loss: -- dB", font=("Arial", 9, "bold"), fg="blue")
lbl_pl_friis.grid(row=19, column=0, columnspan=2, sticky="w", pady=2)
lbl_pl_2ray = tk.Label(frame_inputs, text="2-Ray Path Loss: -- dB", font=("Arial", 9, "bold"), fg="red")
lbl_pl_2ray.grid(row=20, column=0, columnspan=2, sticky="w", pady=2)


frame_plot = ttk.LabelFrame(root, text="Coverage Plot (Log Scale)", padding=10)
frame_plot.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

root.mainloop()
