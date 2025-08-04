import os
import threading
import customtkinter as ctk
#from customtkinter import filedialog
from Surface_Manager import Surface_Manager
from Surface_Manager import Reprojection_Manager




class SurfaceGeneratorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.SM = Surface_Manager() # Create an instance of Surface_Manager
        self.PM = Reprojection_Manager() # Create an instance of Projection_Manager

        self.geometry("800,600")
        self.title("Statewide LiDAR Surface Generator")

        # Configure grid for expansion
        self.grid_rowconfigure(1, weight=1)  # Expand row 1 (log window)
        self.grid_columnconfigure(0, weight=1)  # Expand column width

        
         # **TabView Widget**
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        # **Add Tabs**
        self.tab1 = self.tabview.add("Surface Generation")  # Tab for Generation
        self.tab2 = self.tabview.add("Reprojection")  # Tab for reprojection


        # **Place Both Frames Inside Tab 1**
        self.frame1 = Frame_1(self, self.tab1)  # Frame_1 inside Generation Tab
        self.frame1.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        self.frame2 = Frame_2(self, self.tab2)  # Frame_2 inside reprojection Tab
        self.frame2.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        # self.progress_bar = ctk.CTkProgressBar(self, progress_color="green")
        # self.progress_bar.set(0)
        # self.progress_bar.grid(row=1, column=0, columnspan=1, padx=10, pady=(10, 0), sticky="ew")

        # ✅ Add Expandable Log Window
        self.log_text = ctk.CTkTextbox(self)
        self.log_text.grid(row=3, column=0, padx=(0, 10), pady=(0, 10), sticky="nsew")  # Expand in both directions

        # Start logging updates
        self.after(1000, self.update_log)

    def update_log(self):
        with open("LiDAR_processing.log", "r") as f:
            logs = f.readlines()
        
        # Update the log window with the latest logs
        self.log_text.delete("1.0", ctk.END)  # Clear previous logs
        self.log_text.insert(ctk.END, "".join(logs))  # Display updated logs
        self.log_text.see(ctk.END)  # Auto-scroll to the bottom

        self.after(2000, self.update_log)  # Refresh every 2 seconds




        



class Frame_1(ctk.CTkFrame):  # The Initial Downsampling Frame
    def __init__(self, app, parent):
        super().__init__(master=parent)

        self.app = app
        self.parent = parent
        self.SM = app.SM  # instance of parent

        self.selectedDirectory = ctk.StringVar()  # Initialize selectedDirectory
        self.calculatedNth = ctk.IntVar()  # Initialize calculatedNth
        self.values = []

        self.directoryLabel = ctk.CTkLabel(self, text="Select Point Cloud File(s):")
        self.directoryLabel.grid(row=0, column=0, padx=20, pady=(0, 20))

        self.directoryBtn = ctk.CTkButton(self, text="...", command=self.chooseDirectory)
        self.directoryBtn.grid(row=0, column=1, padx=20, pady=(0, 20))

        self.currentLabel = ctk.CTkLabel(self, text="Current File:")
        self.currentLabel.grid(row=1, column=0, padx=20, pady=(0, 20))

        self.currentEntry = ctk.CTkEntry(self, textvariable=self.SM.basename)
        self.currentEntry.grid(row=1, column=1, padx=20, pady=(0, 20))
        self.currentEntry.configure(state=ctk.DISABLED)

        self.voxelLabel = ctk.CTkLabel(self, text="Grid Spacing (Feet):")
        self.voxelLabel.grid(row=2, column=0, padx=20, pady=(0, 10))

        self.voxelDropdown = ctk.CTkOptionMenu(
            self,
            values=["25", "50"],
            command=self.set_voxel_size
        )
        self.voxelDropdown.set("25")  # Default
        self.voxelDropdown.grid(row=2, column=1, padx=20, pady=(0, 10))


        self.convertBtn = ctk.CTkButton(self, text="Generate", command=self.run_surface_generation, state=ctk.DISABLED)
        self.convertBtn.grid(row=3, column=0, padx=20, pady=20, sticky="ew", columnspan=3)

    def chooseDirectory(self):  # Implement the method to choose a file
        paths = ctk.filedialog.askopenfilenames(filetypes=[("Point Cloud files", ".las .laz")])

        if paths:
            self.SM.paths = list(paths)  # Set the file paths
            self.convertBtn.configure(state=ctk.NORMAL)

    def run_surface_generation(self):
        # Run SM.run() in a separate thread to avoid blocking the UI
        thread = threading.Thread(target=self.SM.run)
        thread.daemon = True  # Ensure the thread will exit when the app closes
        thread.start()

    def set_voxel_size(self, value):
        self.SM.voxel_size = int(value)

                
class Frame_2(ctk.CTkFrame):  # The Reprojection Frame
    def __init__(self, app, parent):
        super().__init__(master=parent)

        self.app = app
        self.parent = parent
        self.PM = app.PM  # instance of parent

        self.selectedDirectory = ctk.StringVar()  # Initialize selectedDirectory
        self.calculatedNth = ctk.IntVar()  # Initialize calculatedNth
        self.values = []

        self.directoryLabel = ctk.CTkLabel(self, text="Select Surface File:")
        self.directoryLabel.grid(row=0, column=0, padx=20, pady=(0, 20))

        self.directoryBtn = ctk.CTkButton(self, text="...", command=self.chooseFile)
        self.directoryBtn.grid(row=0, column=1, padx=20, pady=(0, 20))

        self.currentLabel = ctk.CTkLabel(self, text="Current File:")
        self.currentLabel.grid(row=1, column=0, padx=20, pady=(0, 20))

        self.currentEntry = ctk.CTkEntry(self, textvariable=self.PM.basename)
        self.currentEntry.grid(row=1, column=1, padx=20, pady=(0, 20))
        self.currentEntry.configure(state=ctk.DISABLED)

        self.sourceLabel = ctk.CTkLabel(self, text="Source Coordinate System:")
        self.sourceLabel.grid(row=1, column=0, padx=20, pady=(0, 20))

        self.sourceEntry = ctk.CTkEntry(self, textvariable=self.PM.source)
        self.sourceEntry.grid(row=1, column=1, padx=20, pady=(0, 20))

        self.targetLabel = ctk.CTkLabel(self, text="Target Coordinate System:")
        self.targetLabel.grid(row=2, column=0, padx=20, pady=(0, 20))

        self.targetEntry = ctk.CTkEntry(self, textvariable=self.PM.target)
        self.targetEntry.grid(row=2, column=1, padx=20, pady=(0, 20))

        self.infoLabel = ctk.CTkLabel(self, text="NAD83(HARN) / Indiana East (ftUS) = 2967 \n\n NAD83(HARN) / Indiana West (ftUS) = 2968 \n\n (Source of Indiana Statewide LiDAR)")
        self.infoLabel.grid(row=3, column=0, padx=20, pady=(0, 20))

        self.reprojectBtn = ctk.CTkButton(self, text="Reproject", command=self.run_reprojection, state=ctk.DISABLED)
        self.reprojectBtn.grid(row=4, column=0, padx=20, pady=20, sticky="ew", columnspan=3)

    def chooseFile(self):  # Implement the method to choose a file
        path = ctk.filedialog.askopenfilename(filetypes=[("AutoCAD files", ".dxf")])

        if path:
            self.PM.path.set(path)  # Set the file paths
            basename = os.path.basename(path)  # Get the base name of the file
            self.PM.basename.set(os.path.splitext(basename)[0])  # Set the base name of the file without the extension
            self.PM.directory.set(os.path.dirname(path))  # Set the directory
            self.reprojectBtn.configure(state=ctk.NORMAL)

    def run_reprojection(self):
        # Run PM._run_process() in a separate thread to avoid blocking the UI
        thread = threading.Thread(target=self.PM._run_process)
        thread.daemon = True  # Ensure the thread will exit when the app closes
        thread.start()


if __name__ == "__main__":
    app = SurfaceGeneratorApp()
    app.mainloop()