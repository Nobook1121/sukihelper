import tkinter as tk
from tkinter import messagebox, ttk, Menu
import itertools
import math
import ctypes
import re
import pyautogui

# 处理高DPI屏幕问题
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # Windows 8.1+
except:
    try:
        ctypes.windll.user32.SetProcessDPIAware()  # Windows Vista, 7, 8
    except:
        pass

# 定义7种颜色及其RGB值（编号从1到7）
COLORS = {
    1: (237, 140, 124),   # #ed8c7c
    2: (255, 234, 145),   # #ffea91
    3: (255, 255, 255),   # #ffffff
    4: (132, 189, 241),   # #84bdf1
    5: (204, 177, 245),   # #ccb1f5
    6: (246, 203, 137),   # #f6cb89
    7: (177, 198, 89)     # #b1c659
}

class ColorMixerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("颜色工具 - 混合器")
        self.root.geometry("650x500")
        self.root.resizable(True, True)
        
        self.target_rgb = None
        self.screen_scale = self.get_screen_scale()
        self.is_picking = False
        
        # 创建菜单
        self.create_menu()
        
        # 创建主界面组件
        self.create_widgets()
        
    def get_screen_scale(self):
        """获取屏幕缩放比例"""
        try:
            user32 = ctypes.windll.user32
            return user32.GetDpiForSystem() / 96.0
        except:
            return 1.0
    
    def create_menu(self):
        """创建菜单系统"""
        # 创建菜单栏
        self.menu_bar = Menu(self.root)
        
        # 创建"颜色工具"菜单
        self.color_menu = Menu(self.menu_bar, tearoff=0)
        self.color_menu.add_command(label="颜色混合器", command=self.show_color_mixer, state=tk.DISABLED)
        self.color_menu.add_separator()
        self.color_menu.add_command(label="退出", command=self.root.quit)
        self.menu_bar.add_cascade(label="颜色工具", menu=self.color_menu)
        
        # 创建"工具"菜单（预留）
        self.tools_menu = Menu(self.menu_bar, tearoff=0)
        self.tools_menu.add_command(label="颜色转换", command=self.not_implemented)
        self.tools_menu.add_command(label="调色板生成", command=self.not_implemented)
        self.menu_bar.add_cascade(label="工具", menu=self.tools_menu)
        
        # 创建"帮助"菜单（预留）
        self.help_menu = Menu(self.menu_bar, tearoff=0)
        self.help_menu.add_command(label="使用说明", command=self.not_implemented)
        self.help_menu.add_command(label="关于", command=self.show_about)
        self.menu_bar.add_cascade(label="帮助", menu=self.help_menu)
        
        # 设置菜单栏
        self.root.config(menu=self.menu_bar)
    
    def show_color_mixer(self):
        """显示颜色混合器（当前功能）"""
        # 当前已在主界面，预留切换功能
        pass
    
    def not_implemented(self):
        """提示功能未实现"""
        messagebox.showinfo("提示", "该功能尚未实现，敬请期待！")
    
    def show_about(self):
        """显示关于信息"""
        messagebox.showinfo(
            "关于", 
            "颜色工具 v1.0\n\n一个用于颜色混合计算的工具，可以帮助您找到最佳的颜色组合。"
        )
        
    def create_widgets(self):
        # ========== 可用颜色区域 ==========
        colors_frame = tk.LabelFrame(self.root, text="可用颜色（可重复使用）", padx=10, pady=10)
        colors_frame.pack(fill="x", padx=10, pady=5)
        
        for i, (num, rgb) in enumerate(COLORS.items()):
            frame = tk.Frame(colors_frame)
            frame.grid(row=i//3, column=i%3, padx=5, pady=5, sticky="w")
            
            color_hex = "#{:02x}{:02x}{:02x}".format(rgb[0], rgb[1], rgb[2])
            color_box = tk.Label(frame, width=5, height=2, bg=color_hex, borderwidth=1, relief="solid")
            color_box.pack(side="left")
            
            color_label = tk.Label(frame, text=f"编号 {num}")
            color_label.pack(side="left", padx=5)
        
        # ========== 目标颜色设置区域 ==========
        target_frame = tk.LabelFrame(self.root, text="目标颜色设置", padx=10, pady=10)
        target_frame.pack(fill="x", padx=10, pady=5)
        
        # 选项卡
        tab_control = ttk.Notebook(target_frame)
        
        # ---- 屏幕取色选项卡 ----
        pick_tab = ttk.Frame(tab_control)
        tab_control.add(pick_tab, text="屏幕取色")
        
        # 按钮容器（并排显示取色和计算按钮）
        button_container = tk.Frame(pick_tab)
        button_container.pack(pady=10)
        
        self.pick_button = tk.Button(
            button_container, 
            text="从屏幕取色", 
            command=self.start_screen_pick,
            bg="#2196F3", fg="white",
            padx=10, pady=5, width=12
        )
        self.pick_button.pack(side="left", padx=5)
        
        self.calculate_button = tk.Button(
            button_container, 
            text="开始计算", 
            command=self.calculate_mix, 
            state=tk.DISABLED,  # 选色后启用
            bg="#4CAF50", fg="white",
            padx=10, pady=5, width=12
        )
        self.calculate_button.pack(side="left", padx=5)
        
        # 取色提示
        pick_hint = tk.Label(pick_tab, text="提示：点击取色按钮后，将显示3秒倒计时\n请在倒计时结束前将鼠标移到目标颜色处", 
                            fg="gray", justify="left")
        pick_hint.pack(padx=10, anchor="w")
        
        # ---- 手动输入选项卡 ----
        manual_tab = ttk.Frame(tab_control)
        tab_control.add(manual_tab, text="手动输入")
        
        hex_frame = tk.Frame(manual_tab)
        hex_frame.pack(pady=10)
        
        hex_label = tk.Label(hex_frame, text="十六进制颜色（如 #ffffff 或 ffffff）:")
        hex_label.pack(side="left", padx=5)
        
        self.hex_entry = tk.Entry(hex_frame, width=10)
        self.hex_entry.pack(side="left", padx=5)
        
        hex_button = tk.Button(
            hex_frame, 
            text="确认", 
            command=self.process_hex_input,
            bg="#2196F3", fg="white",
            padx=5
        )
        hex_button.pack(side="left", padx=5)
        
        tab_control.pack(fill="x", padx=5, pady=5)
        
        # 颜色预览与信息（修复显示不全问题）
        self.target_color_label = tk.Label(
            target_frame, 
            width=40, 
            height=2,  # 调整高度，为文字标签留出空间
            bg="white", 
            borderwidth=1, 
            relief="solid"
        )
        self.target_color_label.pack(pady=5)
        
        # RGB信息（自动换行+居中，确保完整显示）
        self.rgb_label = tk.Label(
            target_frame, 
            text="RGB值: 未选择", 
            wraplength=400,  # 超过400px自动换行
            justify="center",  # 文字居中
            font=("微软雅黑", 9)  # 调整字体大小
        )
        self.rgb_label.pack(pady=2)
        
        # 十六进制信息（同样设置自动换行+居中）
        self.hex_label = tk.Label(
            target_frame, 
            text="十六进制: 未选择", 
            wraplength=400, 
            justify="center", 
            font=("微软雅黑", 9)
        )
        self.hex_label.pack(pady=2)
        
        # ========== 底部区域 ==========
        # 提示文字
        self.info_label = tk.Label(
            self.root, 
            text="计算结果将通过新窗口展示", 
            fg="gray"
        )
        self.info_label.pack(pady=10)
        
        # 退出按钮
        exit_button = tk.Button(
            self.root, 
            text="退出程序", 
            command=self.root.quit,
            bg="#f44336", fg="white",
            padx=10, pady=5
        )
        exit_button.pack(side="bottom", pady=20)
    
    def process_hex_input(self):
        """处理手动输入的十六进制颜色"""
        hex_str = self.hex_entry.get().strip()
        hex_pattern = r'^#?([0-9a-fA-F]{3}){1,2}$'
        
        if not re.match(hex_pattern, hex_str):
            messagebox.showerror("输入错误", "请输入有效的十六进制颜色（如 #ffffff 或 ffffff）")
            return
        
        if not hex_str.startswith('#'):
            hex_str = '#' + hex_str
        
        try:
            if len(hex_str) == 4:  # 处理3位缩写（如 #fff）
                r = int(hex_str[1]*2, 16)
                g = int(hex_str[2]*2, 16)
                b = int(hex_str[3]*2, 16)
            else:  # 处理6位格式（如 #ffffff）
                r = int(hex_str[1:3], 16)
                g = int(hex_str[3:5], 16)
                b = int(hex_str[5:7], 16)
            
            self.target_rgb = (r, g, b)
            self.update_target_display((r, g, b), hex_str)
            
        except Exception as e:
            messagebox.showerror("转换错误", f"颜色转换失败：{str(e)}")
    
    def start_screen_pick(self):
        """启动屏幕取色（倒计时模式）"""
        if self.is_picking:
            return
        
        self.is_picking = True
        self.pick_button.config(state=tk.DISABLED)
        self.calculate_button.config(state=tk.DISABLED)
        
        # 倒计时窗口
        self.countdown_win = tk.Toplevel(self.root)
        self.countdown_win.overrideredirect(True)
        self.countdown_win.attributes("-topmost", True)
        self.countdown_win.geometry("200x100+{}+{}".format(
            self.root.winfo_screenwidth()//2 - 100,
            self.root.winfo_screenheight()//2 - 50
        ))
        
        self.countdown_label = tk.Label(
            self.countdown_win, 
            text="准备取色...\n3秒后捕获鼠标颜色", 
            font=("Arial", 14), bg="yellow"
        )
        self.countdown_label.pack(expand=True)
        
        self.root.attributes("-disabled", True)
        self.countdown_seconds = 3
        self.root.after(1000, self.update_countdown)
    
    def update_countdown(self):
        """更新倒计时"""
        if self.countdown_seconds > 0:
            self.countdown_label.config(text=f"即将取色...\n{self.countdown_seconds}秒")
            self.countdown_seconds -= 1
            self.root.after(1000, self.update_countdown)
        else:
            self.countdown_label.config(text="正在取色...")
            self.root.after(100, self.capture_color)
    
    def capture_color(self):
        """捕获鼠标位置颜色"""
        try:
            x, y = pyautogui.position()
            r, g, b = pyautogui.pixel(x, y)
            self.target_rgb = (r, g, b)
            hex_code = "#{:02x}{:02x}{:02x}".format(r, g, b)
            self.update_target_display((r, g, b), hex_code)
            
            messagebox.showinfo("取色成功", f"颜色：{hex_code}\nRGB：({r}, {g}, {b})")
            
        except Exception as e:
            messagebox.showerror("取色错误", f"获取颜色失败：{str(e)}")
        finally:
            self.countdown_win.destroy()
            self.root.attributes("-disabled", False)
            self.is_picking = False
            self.pick_button.config(state=tk.NORMAL)
            if self.target_rgb:
                self.calculate_button.config(state=tk.NORMAL)
    
    def update_target_display(self, rgb, hex_code):
        """更新目标颜色显示"""
        self.target_color_label.config(bg=hex_code)
        self.rgb_label.config(text=f"RGB值: {rgb}")
        self.hex_label.config(text=f"十六进制: {hex_code}")
        self.hex_entry.delete(0, tk.END)
        self.hex_entry.insert(0, hex_code.lstrip('#'))
    
    def show_result_window(self, best_combo, mixed_rgb, diff, target_rgb):
        """弹窗显示计算结果"""
        result_win = tk.Toplevel(self.root)
        result_win.title("最佳配色方案")
        result_win.geometry("500x320")
        result_win.resizable(False, False)
        result_win.attributes("-topmost", True)
        
        # 标题
        tk.Label(result_win, text="推荐配色方案（可重复用颜料）", font=("Arial", 14, "bold")).pack(pady=10)
        
        # 目标颜色
        target_frame = tk.LabelFrame(result_win, text="目标颜色")
        target_frame.pack(fill="x", padx=20, pady=5)
        
        target_hex = "#{:02x}{:02x}{:02x}".format(*target_rgb)
        tk.Label(target_frame, width=10, height=2, bg=target_hex, borderwidth=1, relief="solid")\
            .pack(side="left", padx=10, pady=5)
        tk.Label(target_frame, text=f"RGB: {target_rgb}\n差异值: {diff:.2f}").pack(side="left", padx=10)
        
        # 推荐颜色组合
        combo_frame = tk.LabelFrame(result_win, text="推荐使用的颜色（可重复）")
        combo_frame.pack(fill="x", padx=20, pady=5)
        
        combo_container = tk.Frame(combo_frame)
        combo_container.pack(padx=10, pady=5, fill="x", expand=True)
        
        for i, num in enumerate(best_combo):
            rgb = COLORS[num]
            hex_color = "#{:02x}{:02x}{:02x}".format(*rgb)
            
            color_frame = tk.Frame(combo_container)
            color_frame.grid(row=0, column=i, padx=10, pady=5, sticky="nsew")
            combo_container.grid_columnconfigure(i, weight=1)
            
            tk.Label(color_frame, width=8, height=2, bg=hex_color, borderwidth=1, relief="solid")\
                .pack(pady=(0, 5))
            tk.Label(color_frame, text=f"编号 {num}").pack()
        
        # 混合后颜色
        mixed_frame = tk.LabelFrame(result_win, text="混合后颜色")
        mixed_frame.pack(fill="x", padx=20, pady=5)
        
        mixed_hex = "#{:02x}{:02x}{:02x}".format(
            int(round(mixed_rgb[0])),
            int(round(mixed_rgb[1])),
            int(round(mixed_rgb[2]))
        )
        tk.Label(mixed_frame, width=10, height=2, bg=mixed_hex, borderwidth=1, relief="solid")\
            .pack(side="left", padx=10, pady=5)
        tk.Label(mixed_frame, text=f"RGB: ({mixed_rgb[0]:.2f}, {mixed_rgb[1]:.2f}, {mixed_rgb[2]:.2f})")\
            .pack(side="left", padx=10)
        
        # 关闭按钮
        tk.Button(result_win, text="关闭", command=result_win.destroy, width=15).pack(pady=10)
    
    def calculate_difference(self, target, mixed):
        """计算颜色差异（欧几里得距离）"""
        r_diff = target[0] - mixed[0]
        g_diff = target[1] - mixed[1]
        b_diff = target[2] - mixed[2]
        return math.sqrt(r_diff**2 + g_diff**2 + b_diff**2)
    
    def find_best_combination(self, target_rgb):
        """寻找最优三色组合（允许重复）"""
        best_diff = float('inf')
        best_combo = None
        best_mixed = None
        
        for combo in itertools.product(COLORS.keys(), repeat=3):
            r = (COLORS[combo[0]][0] + COLORS[combo[1]][0] + COLORS[combo[2]][0]) / 3
            g = (COLORS[combo[0]][1] + COLORS[combo[1]][1] + COLORS[combo[2]][1]) / 3
            b = (COLORS[combo[0]][2] + COLORS[combo[1]][2] + COLORS[combo[2]][2]) / 3
            mixed = (r, g, b)
            
            diff = self.calculate_difference(target_rgb, mixed)
            if diff < best_diff:
                best_diff = diff
                best_combo = combo
                best_mixed = mixed
        
        return best_combo, best_mixed, best_diff
    
    def calculate_mix(self):
        """触发计算逻辑"""
        if not self.target_rgb:
            messagebox.showwarning("提示", "请先选择或输入目标颜色")
            return
        
        self.calculate_button.config(state=tk.DISABLED)
        try:
            best_combo, mixed_rgb, diff = self.find_best_combination(self.target_rgb)
            self.show_result_window(best_combo, mixed_rgb, diff, self.target_rgb)
        except Exception as e:
            messagebox.showerror("计算错误", f"计算失败：{str(e)}")
        finally:
            self.calculate_button.config(state=tk.NORMAL)

def main():
    root = tk.Tk()
    app = ColorMixerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
    