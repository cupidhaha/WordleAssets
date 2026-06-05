import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageStat

class SpriteSplitterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sprite Atlas 拆分工具")
        self.root.geometry("500x480")
        self.root.resizable(False, False)

        # 变量初始化
        self.image_path = tk.StringVar()
        self.output_path = tk.StringVar(value="parts")
        self.tile_w = tk.StringVar(value="100")
        self.tile_h = tk.StringVar(value="100")
        self.filter_mode = tk.StringVar(value="none")

        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 1. 选择图片
        ttk.Label(main_frame, text="选择精灵图 (Sprite Atlas):", font=('Helvetica', 9, 'bold')).pack(anchor=tk.W)
        file_frame = ttk.Frame(main_frame)
        file_frame.pack(fill=tk.X, pady=(5, 15))
        ttk.Entry(file_frame, textvariable=self.image_path).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(file_frame, text="浏览...", command=self.select_file).pack(side=tk.RIGHT)

        # 2. 设置尺寸
        size_frame = ttk.LabelFrame(main_frame, text=" 尺寸设置 (px) ", padding="10")
        size_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(size_frame, text="宽度:").grid(row=0, column=0, padx=5)
        ttk.Entry(size_frame, textvariable=self.tile_w, width=10).grid(row=0, column=1, padx=10)
        
        ttk.Label(size_frame, text="高度:").grid(row=0, column=2, padx=5)
        ttk.Entry(size_frame, textvariable=self.tile_h, width=10).grid(row=0, column=3, padx=10)

        # 3. 过滤模式
        filter_frame = ttk.LabelFrame(main_frame, text=" 智能过滤 (防止末尾废图) ", padding="10")
        filter_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Radiobutton(filter_frame, text="关闭 (保留所有)", variable=self.filter_mode, value="none").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(filter_frame, text="过滤全透明", variable=self.filter_mode, value="alpha").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(filter_frame, text="过滤透明+全黑", variable=self.filter_mode, value="both").pack(side=tk.LEFT, padx=10)

        # 4. 输出路径
        ttk.Label(main_frame, text="输出目录 (开始前将清空该目录):", font=('Helvetica', 9, 'bold')).pack(anchor=tk.W)
        out_frame = ttk.Frame(main_frame)
        out_frame.pack(fill=tk.X, pady=(5, 20))
        ttk.Entry(out_frame, textvariable=self.output_path).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(out_frame, text="更改...", command=self.select_output_dir).pack(side=tk.RIGHT)

        # 5. 执行按钮
        self.run_btn = ttk.Button(main_frame, text="清空目录并开始拆分", command=self.process)
        self.run_btn.pack(fill=tk.X, ipady=10)

        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(main_frame, textvariable=self.status_var, foreground="#666").pack(side=tk.BOTTOM, pady=(10, 0))

    def select_file(self):
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp")])
        if path:
            self.image_path.set(path)
            base_dir = os.path.dirname(path)
            new_output_dir = os.path.join(base_dir, "parts")
            self.output_path.set(new_output_dir)
            self.status_var.set(f"输出目录已指向源图下的 /parts/")

    def select_output_dir(self):
        path = filedialog.askdirectory()
        if path:
            self.output_path.set(path)

    def should_skip(self, img):
        mode = self.filter_mode.get()
        if mode == "none": return False
        stats = ImageStat.Stat(img)
        if img.mode == 'RGBA' and stats.mean[3] < 0.1:
            return True
        if mode == "both" and sum(stats.mean[:3]) < 0.3:
            return True
        return False

    def process(self):
        img_path = self.image_path.get()
        out_dir = self.output_path.get()
        
        if not img_path or not os.path.exists(img_path):
            messagebox.showerror("错误", "请先选择精灵图文件")
            return
        
        try:
            tw, th = int(self.tile_w.get()), int(self.tile_h.get())
            
            # --- 核心逻辑：清空目标文件夹 ---
            if os.path.exists(out_dir):
                # 遍历并删除文件，不直接删文件夹以防由于权限/占用导致失败
                for filename in os.listdir(out_dir):
                    file_path = os.path.join(out_dir, filename)
                    try:
                        if os.path.isfile(file_path) or os.path.islink(file_path):
                            os.unlink(file_path)
                        elif os.path.isdir(file_path):
                            shutil.rmtree(file_path)
                    except Exception as e:
                        print(f'无法删除 {file_path}. 原因: {e}')
            else:
                os.makedirs(out_dir)

            with Image.open(img_path) as img:
                orig_img = img.convert("RGBA")
                w, h = orig_img.size
                cols, rows = w // tw, h // th

                saved_count = 1 # --- 核心逻辑：从 1 开始命名 ---
                for y in range(rows):
                    for x in range(cols):
                        box = (x * tw, y * th, x * tw + tw, y * th + th)
                        tile = orig_img.crop(box)
                        
                        if self.should_skip(tile): continue
                        
                        tile.save(os.path.join(out_dir, f"{saved_count}.png"))
                        saved_count += 1
                
                real_saved = saved_count - 1
                self.status_var.set(f"完成！已清空旧文件并生成 {real_saved} 张新图。")
                messagebox.showinfo("成功", f"处理完成！\n目录已清空并重新生成：{real_saved} 张图片。\n命名从 1.png 开始。")
            
        except Exception as e:
            messagebox.showerror("错误", f"发生意外: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SpriteSplitterGUI(root)
    root.mainloop()