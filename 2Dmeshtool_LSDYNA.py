import ansa
from ansa import guitk
import os
import ansa
from ansa import base
from ansa import constants
from ansa import mesh
import numpy as np
 
def add_function_name():       #Function to create the GUI layout
	TopWindow = guitk.BCWindowCreate("SHEET_Meshing Tool", guitk.constants.BCOnExitDestroy)
	BCFrame_1 = guitk.BCFrameCreate(TopWindow)
	BCBoxLayout_1 = guitk.BCBoxLayoutCreate(BCFrame_1, guitk.constants.BCVertical)  #creates a blank layout
	
	BCSeparator_1 = guitk.BCSeparatorCreate(BCBoxLayout_1)
	BCLabel_3 = guitk.BCLabelCreate(BCBoxLayout_1, "Home Directory")
	HOME = guitk.BCLineEditPathCreate(BCBoxLayout_1, guitk.constants.BCHistoryFolders, "Home Directory", guitk.constants.BCHistoryOpen, "")
	BCSeparator_2 = guitk.BCSeparatorCreate(BCBoxLayout_1)
	BCLabel_4 = guitk.BCLabelCreate(BCBoxLayout_1, 'Enter fields seperated by ","')
	BCFrame_2 = guitk.BCFrameCreate(BCBoxLayout_1)
	BCBoxLayout_2 = guitk.BCBoxLayoutCreate(BCFrame_2, guitk.constants.BCHorizontal)
	BCLabel_1 = guitk.BCLabelCreate(BCBoxLayout_2, "CATPart files ")
	CATFILES = guitk.BCLineEditCreate(BCBoxLayout_2, "")
	BCFrame_3 = guitk.BCFrameCreate(BCBoxLayout_1)
	BCBoxLayout_3 = guitk.BCBoxLayoutCreate(BCFrame_3, guitk.constants.BCHorizontal)
	BCLabel_2  = guitk.BCLabelCreate(BCBoxLayout_3, "Mesh Size     ")
	MESHSIZE = guitk.BCLineEditCreate(BCBoxLayout_3, "")
	BCFrame_4 = guitk.BCFrameCreate(BCBoxLayout_1)
	BCBoxLayout_4 = guitk.BCBoxLayoutCreate(BCFrame_4, guitk.constants.BCHorizontal)
	BCLabel_3  = guitk.BCLabelCreate(BCBoxLayout_4, "Extensometer Distance (mm)     ")
	EXTDIST = guitk.BCLineEditCreate(BCBoxLayout_4, "")
	BCFrame_5 = guitk.BCFrameCreate(BCBoxLayout_1)
	BCBoxLayout_5 = guitk.BCBoxLayoutCreate(BCFrame_5, guitk.constants.BCHorizontal)
	BCLabel_4  = guitk.BCLabelCreate(BCBoxLayout_5, "END TIME(ms)    ")
	ENDTIME = guitk.BCLineEditCreate(BCBoxLayout_5, "")
	BCFrame_6 = guitk.BCFrameCreate(BCBoxLayout_1)
	BCBoxLayout_6 = guitk.BCBoxLayoutCreate(BCFrame_6, guitk.constants.BCHorizontal)
	BCLabel_5  = guitk.BCLabelCreate(BCBoxLayout_6, "Maximum Displacement (mm)     ")
	MAXDISP = guitk.BCLineEditCreate(BCBoxLayout_6, "")
	BCFrame_7 = guitk.BCFrameCreate(BCBoxLayout_1)
	BCBoxLayout_7 = guitk.BCBoxLayoutCreate(BCFrame_7, guitk.constants.BCHorizontal)
	BCLabel_6  = guitk.BCLabelCreate(BCBoxLayout_7, "Disregard Includes     ")
	DIS_INC = guitk.BCLineEditCreate(BCBoxLayout_7, "on/off")
	BCDialogButtonBox_1 = guitk.BCDialogButtonBoxCreate(TopWindow)
	guitk.BCWindowSetAcceptFunction(TopWindow,MeshTool,[HOME,CATFILES,MESHSIZE,EXTDIST,ENDTIME,MAXDISP,DIS_INC])
	guitk.BCShow(TopWindow)
	
def edit_quality_criteria(filepath,mesh_size):   #Function to edit the min height, min_length, and max_length in quality_criteria.ansa_qual file based on the mesh size.
	
	def edit_lines(mesh_size): #creates list of edit items
		edit_values = [0.8 * mesh_size, 0.7 * mesh_size, 1.2 * mesh_size, 1.3 * mesh_size]
		edit_items = []
		for edits in edit_values:
			k = 6 - len(str(edits))
			b = ""
			while k != 0:
				b += " "
				k -= 1
			b = b + str(edits)
			edit_items.append(b)
		return edit_items
		
	file_path=filepath+"quality_criteria.ansa_qual"
	with open(file_path, 'r') as file: #opens and reads the quality criteria file as a list of lines
		content = file.readlines()
	edit_list = edit_lines(mesh_size)
	edit_rows = [18, 21, 22]   #line number corressponding to min height, min length, and max length respectively.
	for i, row in enumerate(edit_rows):  # the set of code replaces the values in the good and failed columns based on the mesh size
		line = content[row]
		if i == 0 or i == 1:
			line = line[:149] + edit_list[0] + line[155:171] + edit_list[1] + line[177:]
		else:
			line = line[:149] + edit_list[2] + line[155:171] + edit_list[3] + line[177:]
		content[row] = line
		
	str_num=str(mesh_size).split(".")  #creates a new filename for quality criteria based on mesh size
	if int(str_num[0])==0:
		new_file_path=filepath+ "mesh"+str_num[0]+"p"+str_num[1]+"mm.ansa_qual"
	else:
		new_file_path=filepath+ "mesh"+str_num[0]+"mm.ansa_qual"
	with open(new_file_path, 'w') as file:   #write the edited quality criteria in a new file and saves in the Home folder
		file.writelines(content)
	return new_file_path

def Import_File(address,Home): #Function imports the CATPARTFILE.
	base.Clear()
	base.Open(address)

def Transfrom_Part(COG) :  #Function to get the part COG, dimensions, faces, and cons. Creates mid surface.
	part = base.CollectEntities(0, None, "ANSAPART")
	COG = base.GetPartCogAndPrincipalInertiaVectors(part[0])
	base.TranslatePart(part[0], "MOVE", -COG[0],-COG[1],-COG[2])
	flag=0
	for i in  base.CollectEntities(0, None, "FACE"):
		flag+=1
		(x, y, z) = base.Cog(i)
		b= np.array([[i._id, x,y, z,(x**2+y**2+z**2)**0.5]])
		Face_List=b if flag==1 else np.concatenate((Face_List,b), axis=0)
	XYZDIST=np.array([abs(Face_List[Face_List[:,1].argsort()][0,1]-Face_List[Face_List[:,1].argsort()][-1,1]),abs(Face_List[Face_List[:,2].argsort()][0,2]-Face_List[Face_List[:,2].argsort()][-1,2]),abs(Face_List[Face_List[:,3].argsort()][0,3]-Face_List[Face_List[:,3].argsort()][-1,3])])
	
	
	DisMax=np.zeros(3)
	for i in range(1,4):
		DisMax[i-1]=np.power(np.sum(np.power(Face_List[Face_List[:,i].argsort()][0,1:4]-Face_List[Face_List[:,i].argsort()][-1,1:4],2)),0.5)
	PartAxis=np.argmax(XYZDIST)
	Xaxis=(100,0,0,-100,0,0)
	Yaxis=(0,100,0,0,-100,0)
	Zaxis=(0,0,100,0,0,-100)
	AX={1:Xaxis, 0: Yaxis, 2: Zaxis}
	if PartAxis != 2:
		(rx1,ry1,rz1,rx2,ry2,rz2)=AX[PartAxis]
		base.RotatePart(part[0],transformation_mode="MOVE", x1=rx1, y1=ry1, z1= rz1, x2=rx2, y2=ry2, z2= rz2, angle=90)
	PartThick=np.argmin(XYZDIST)
	if PartThick ==1:
		(rx1,ry1,rz1,rx2,ry2,rz2)=AX[2]
		base.RotatePart(part[0],transformation_mode="MOVE", x1=rx1, y1=ry1, z1= rz1, x2=rx2, y2=ry2, z2= rz2, angle=90)
	flag=0
	for i in  base.CollectEntities(0, None, "FACE"):
		flag+=1
		(x, y, z) = base.Cog(i)
		b= np.array([[i._id, x,y, z,(x**2+y**2+z**2)**0.5]])
		Face_List=b if flag==1 else np.concatenate((Face_List,b), axis=0)
	xyzdim=[]
	for i in range(1,4):
		min_val=Face_List[:,i].min()
		max_val=Face_List[:,i].max()
		dist=abs(min_val-max_val)
		xyzdim.append(dist)
	min_axis=np.argmin(xyzdim)+1
	max_axis=np.argmax(xyzdim)	+1
	Top_Face=int(Face_List[Face_List[:,max_axis].argsort()][-1,0])
	Bottom_Face=int(Face_List[Face_List[:,max_axis].argsort()][0,0])
	Front_Face=int(Face_List[Face_List[:,min_axis].argsort()][-1,0])
	Back_Face=int(Face_List[Face_List[:,min_axis].argsort()][0,0])
	COG_OUT=np.concatenate(([Face_List[Face_List[:,max_axis].argsort()][-1,1:-1]], [Face_List[Face_List[:,max_axis].argsort()][0,1:-1]]),axis=0)
	F={Top_Face: "Top_Face", Bottom_Face: "Bottom_Face", Back_Face: "Back_Face", Front_Face: "Front_Face" }
	FID=[]
	OrigProp=base.CollectEntities(constants.LSDYNA, None, "__PROPERTIES__")
	OrigMat=base.CollectEntities(constants.LSDYNA, None, "__MATERIALS__")
	for i in F:
		base.SetEntityCardValues(constants.LSDYNA, base.GetEntity(constants.LSDYNA, "FACE", i), {'Name': F[i]})
	Face_ID=[Top_Face, Bottom_Face, Front_Face, Back_Face]
	F1=base.GetEntity(constants.LSDYNA, "FACE",Back_Face)	
	F2=base.GetEntity(constants.LSDYNA, "FACE", Front_Face)
	ansa.base.OffsetFaces(XYZDIST[PartThick]/2, "KEEP",F2, part[0],base.CreateEntity(constants.LSDYNA, "SECTION_SHELL",{'Name': 'Sheet'})) # extracts the mid surface from the model

	for i in OrigProp:
		base.DeleteEntity(i, True) # deletes other entitites except the mid surface
		
	for i in OrigMat:
		base.DeleteEntity(i, True) #deletes the default applied material
	flag=0
	for i in  base.CollectEntities(0, None, "CONS"):  #recognize the top and bottom con to extract the nodes and apply boundary condition.
		flag+=1
		(x, y, z) = base.Cog(i)
		b= np.array([[i._id, x,y, z,(x**2+y**2+z**2)**0.5]])
		CON_List=b if flag==1 else np.concatenate((CON_List,b), axis=0)
	Top_CON=int(CON_List[CON_List[:,3].argsort()][-1,0])
	Bottom_CON=int(CON_List[CON_List[:,3].argsort()][0,0])
	C={Top_CON: "Top_CON", Bottom_CON: "Bottom_CON"}
	for i in C:
		base.SetEntityCardValues(constants.LSDYNA, base.GetEntity(constants.LSDYNA, "CONS", i), {'Name': C[i]})
	CON_ID=[Top_CON, Bottom_CON]
	COG_OUT=np.concatenate(([CON_List[CON_List[:,3].argsort()][-1,1:-1]], [CON_List[CON_List[:,3].argsort()][0,1:-1]]),axis=0)
	return (CON_ID,xyzdim)	

def Shell_Mesh(Mesh_Size):   #Function to mesh the mid surface
	mesh.ApplyNewLengthToMacros(str(Mesh_Size))
	mesh.SetMeshParamTargetLength('absolute', Mesh_Size)
	mesh.CreateBestMesh()
	base.All()

	
def Create_Func_Material(thick, end_time, max_disp, inc_mod, inc_mat): #Function defines the behaviour curve, displacement curve, and hourglass
	Behaviour=base.CreateEntity(constants.LSDYNA, "DEFINE_CURVE", {'Name': 'Behaviour', 'LCID': 1001})
	base.SetLoadCurveData(Behaviour,((0,0),(1,100)))
	base.AddToInclude(inc_mat, Behaviour)
	Move=base.CreateEntity(constants.LSDYNA, "DEFINE_CURVE", {'Name': 'Move', 'LCID': 1002})
	base.SetLoadCurveData(Move,((0,0),(end_time,max_disp)))
	base.AddToInclude(inc_mod, Move)
	vals = {'Name': 'MATERIAL', 'MID': 101, "RO": 7.82e-6, "E":210, "PR": 0.3, "LCSS": 1001}
	MAT=base.CreateEntity(constants.LSDYNA, "MAT24 MAT_PIECEWISE_LINEAR_PLASTICITY", vals)
	for i in base.CollectEntities(constants.LSDYNA,None,"__PROPERTIES__"):
		base.SetEntityCardValues(constants.LSDYNA,i,{"MID": 101 })
	base.DeleteEntity(base.CollectEntities(constants.LSDYNA,None,"MAT1 MAT_ELASTIC"))
	base.SetEntityCardValues(constants.LSDYNA,base.CollectEntities(constants.LSDYNA,None,"MAT24 MAT_PIECEWISE_LINEAR_PLASTICITY")[0],{"MID": 1,"DEFINED":"YES"})	
	base.AddToInclude(inc_mat, MAT)
	base.CreateEntity(constants.LSDYNA, "HOURGLASS", {"HGID":1, "HIQ":8, "QM":0.1, "IBQ":0, "Q1":1.5, "Q2":0.06, "QB":0.1, "QW":0.1, "Name":"HOURGLASS"})
	section_shell=base.CollectEntities(constants.LSDYNA,None, "SECTION_SHELL")[0]
	base.SetEntityCardValues(constants.LSDYNA,section_shell,{'HGID':1, 'ELFORM':16, 'SHRF':0.8333,  'NIP':5, 'PROPT':1.0, 'T1':np.min(thick) })
	base.AddToInclude(inc_mod, section_shell)

	
def Create_BC(CON_Name,CON_ID, inc_mod): #Function creates the boundary condition at the top and bottom cons
	
	for i in [0,1]:
		CON_Nodes=base.CollectEntities(constants.LSDYNA,base.GetEntity(constants.LSDYNA, "CONS",CON_ID[i]),'NODE')
		set1 = base.CreateEntity(constants.LSDYNA, "SET", {'SID': i+1, 'Name': "Node_SET_"+CON_Name[i], "OUTPUT TYPE": "SET_NODE"})
		base.AddToSet(set1, CON_Nodes)		
		base.AddToInclude(inc_mod, set1)	
	top_fix=base.CreateEntity(constants.LSDYNA,"BOUNDARY_SPC(SET)",{"NSID":1, "c":12456, "Name":"FIXED_TOP_NODES"})
	base.AddToInclude(inc_mod, top_fix)
	bottom_fix=base.CreateEntity(constants.LSDYNA,"BOUNDARY_SPC(SET)",{"NSID":2, "c":123456, "Name":"FIXED_BOTTOM_NODES"})
	base.AddToInclude(inc_mod, bottom_fix)
	top_move=base.CreateEntity(constants.LSDYNA,"BOUNDARY_PRESCRIBED_MOTION",{"by":"set","Set/Box":"_SET","NSID":1, "DOF": "3 Z-tra","VAD": "2 Disp", "LCID":1002, "SF":1, "Name":"MOVE_TOP_NODES"})
	base.AddToInclude(inc_mod, top_move)
	
def database_control_options(xyzdist, Extenso_Dist, Mesh_Size, Home, end_time, inc_mod, inc_db):  #Function defines the database and control settings
	x=xyzdist[0]
	y=xyzdist[1]
	part = base.CollectEntities(0, None, "ANSAPART")
	COG = base.Cog(part[0])
	z1=Extenso_Dist/2
	coordinates=[[COG[0],COG[1],COG[2]+z1], [COG[0],COG[1],COG[2]-z1]]
	nodes=base.NearestNode(coordinates, Mesh_Size)
	DB_NODE=base.CreateEntity(constants.LSDYNA,"DATABASE_HISTORY_NODE",{"NODE1":nodes[0]._id, "NODE2":nodes[1]._id, "Name": "Database History Node"})
	base.AddToInclude(inc_mod, DB_NODE)
	elements=base.CollectEntities(constants.LSDYNA, None, 'ELEMENT_SHELL')
	base.AddToInclude(inc_mod, elements)
	element_list=[]
	for i in elements:
		a=[]
		nodes=base.CollectEntities(constants.LSDYNA, i , 'NODE')
		for j in nodes:
			if j.position[2]<=coordinates[0][2] and j.position[2]>=coordinates[1][2]:
				a.append(True)
			else:
				a.append(False)
		if all(item==True for item in a):
			element_list.append(i._id)
	EID_list={"EID"+str(i+1):eid for i,eid in enumerate(element_list)}
	vals={"Name": "Database History Shell"}
	EID_list.update(vals)
	DB_SHEL=base.CreateEntity(constants.LSDYNA,"DATABASE_HISTORY_SHELL", EID_list)
	base.AddToInclude(inc_mod, DB_SHEL)
	
	set2 = base.CreateEntity(constants.LSDYNA, "SET", {'SID': 3, 'Name': "cross_section_plane", "OUTPUT TYPE": "SET_PART"})
	base.AddToSet(set2, part[0])
	base.AddToInclude(inc_mod, set2)
	if np.argmin(xyzdist)==0:
		cs_plane=base.CreateEntity(constants.LSDYNA, "DATABASE_CROSS_SECTION_PLANE", {"Name": "cross_section_centre_pos", "PSID":3, "XCT": -1, "YCT": 25, "ZCT":COG[2], "XCH":-1, "YCH":25, "ZCH":COG[2]+15, "RADIUS":0, "XHEV":-1, "YHEV": -25, "ZHEV":COG[2], "LENL": 50, "LENM":5, "ITYPE": "Rig.Body", "ID":0})
	elif np.argmin(xyzdist)==1:
		cs_plane=base.CreateEntity(constants.LSDYNA, "DATABASE_CROSS_SECTION_PLANE", {"Name": "cross_section_centre_pos", "PSID":3, "XCT": -25, "YCT": -1, "ZCT":COG[2], "XCH":-25, "YCH":-1, "ZCH":COG[2]+15, "RADIUS":0, "XHEV":25, "YHEV": -1, "ZHEV":COG[2], "LENL": 50, "LENM":5, "ITYPE": "Rig.Body", "ID":0})
	base.AddToInclude(inc_mod, cs_plane)
	db_params=base.CreateEntity(constants.LSDYNA,"DATABASE",{})
	base.InputLSDyna(filename=Home+"database_parameters.key", model_action="merge_model", header="merge")
	base.AddToInclude(inc_db, db_params)
	base.CreateEntity(constants.LSDYNA,"CONTROL",{})
	base.InputLSDyna(filename=Home+"control_parameters.key", model_action="merge_model", header="merge")
	control = base.GetGlobalControl(constants.LSDYNA)
	control.set_entity_values(constants.LSDYNA, {'TERMINATION_ENDTIM': end_time})
	base.AddToInclude(inc_db, control)

def CreateOutputFolders(Home,Mesh_Size,File_Name,Extenso_Dist, end_time, max_disp): #Function creates paths for the creation of output folder
	if len(end_time)==1:
		end_time=end_time*len(File_Name)
	flag=0
	FolderArray=np.array([[]])
	for i in Mesh_Size:
		Split=str(i).split(".")			
		MeshSizeFolder=Home+"Maille"+Split[0]+"mm" if int(Split[1])==0 else Home+"Maille"+Split[0]+"p"+Split[1]+"mm"
		if  not os.path.exists(MeshSizeFolder): os.mkdir(MeshSizeFolder)
		for k, j in enumerate(File_Name):
			FileNameFolder=MeshSizeFolder+r"/"+j.split(".")[0]
			if  not os.path.exists(FileNameFolder): os.mkdir(FileNameFolder)
			FolderArray=[[i,j,str(Extenso_Dist[k]), str(end_time[k]), str(max_disp[k]), FileNameFolder]] if flag==0 else np.concatenate((FolderArray,[[i,j,str(Extenso_Dist[k]), str(end_time[k]), str(max_disp[k]), FileNameFolder]]),axis=0)
			flag=1
	return(FolderArray)
	
def Dyna_File_Gen(Home,File_Name,Mesh_Size,OutputFolder, Extenso_Dist, end_time, max_disp,dis_inc): 
#Function creates the dyna file, all the above functions are called inside this function in a sequence.
	filename=os.path.splitext(File_Name)[0]
	CON_Name=['Top_CON', 'Bottom_CON']
	Import_File(Home+File_Name,Home)
	mesh.ReadMeshParams(Home+"SHELL_MESH.ansa_mpar")
	qc_filepath=edit_quality_criteria(Home,Mesh_Size)
	mesh.ReadQualityCriteria(qc_filepath)
	(CON_ID,XYZDIST)=Transfrom_Part(COG=0)
	Shell_Mesh(Mesh_Size)
	INC_MAT=base.CreateEntity(constants.LSDYNA, "INCLUDE", {'Name':filename+'_MAT.key'})
	INC_MOD=base.CreateEntity(constants.LSDYNA, "INCLUDE", {'Name':filename+'_MODEL.key'})
	INC_DB=base.CreateEntity(constants.LSDYNA, "INCLUDE", {'Name':filename+'_CONTROLCARDS_DB_PARAM.key'})
	nodes=base.CollectEntities(constants.LSDYNA, None, 'NODE')
	base.AddToInclude(INC_MOD, nodes)
	Create_Func_Material(XYZDIST, end_time, max_disp, INC_MOD,INC_MAT)
	Create_BC(CON_Name,CON_ID, INC_MOD)
	database_control_options(XYZDIST, Extenso_Dist, Mesh_Size,Home, end_time, INC_MOD,INC_DB)
	if str(dis_inc).lower()=="on":
		base.OutputLSDyna(filename=OutputFolder+r"/"+filename+".key", disregard_includes="on", comment_output_field_labels="on", format="R13")
	elif str(dis_inc).lower()=="off":
		base.OutputLSDyna(filename=OutputFolder+r"/"+filename+".DYN", disregard_includes="off", comment_output_field_labels="on", format="R13")

def MeshTool(w,data): #Function takes input from the GUI and passes it to Dyna_File_Gen() function.
	HOME=guitk.BCLineEditPathLineEditText(data[0])
	CATFILES=guitk.BCLineEditGetText(data[1])
	MESH=guitk.BCLineEditGetText(data[2])
	EXTDIST=guitk.BCLineEditGetText(data[3])
	ENDTIME=guitk.BCLineEditGetText(data[4])
	MAXDISP=guitk.BCLineEditGetText(data[5])
	DIS_INC=guitk.BCLineEditGetText(data[6])
	Home=HOME
	Mesh_Size=list(map(float, list(MESH.split(","))))
	Ext_Dist=list(map(float, list(EXTDIST.split(","))))
	End_Time=list(map(float, list(ENDTIME.split(","))))
	Max_Disp=list(map(float, list(MAXDISP.split(","))))
	File_Name=list(CATFILES.split(","))	
	OutputFolderArray=np.array(CreateOutputFolders(Home,Mesh_Size,File_Name,Ext_Dist,End_Time, Max_Disp))
	for i in range(0,OutputFolderArray.shape[0]):
		Mesh_Size=float(OutputFolderArray[i,0]) if "." in OutputFolderArray[i,0] else int(OutputFolderArray[i,0]) 
		File_Name=OutputFolderArray[i,1]
		Extenso_Dist=float(OutputFolderArray[i,2])
		end_time=float(OutputFolderArray[i,3])
		max_disp=float(OutputFolderArray[i,4])
		OutputFolder=OutputFolderArray[i,5]
		Dyna_File_Gen(Home,File_Name,Mesh_Size,OutputFolder, Extenso_Dist, end_time, max_disp, DIS_INC)	
	
if base.CurrentDeck() !=constants.LSDYNA:
	base.SetCurrentDeck(constants.LSDYNA)
add_function_name()

