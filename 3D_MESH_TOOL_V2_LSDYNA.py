import ansa
from ansa import guitk
import os
import ansa
from ansa import base
from ansa import constants
from ansa import mesh
import numpy as np
 
def add_function_name():      #Function to create the GUI layout
	TopWindow = guitk.BCWindowCreate("3D Meshing Tool", guitk.constants.BCOnExitDestroy)
	BCFrame_1 = guitk.BCFrameCreate(TopWindow)
	BCBoxLayout_1 = guitk.BCBoxLayoutCreate(BCFrame_1, guitk.constants.BCVertical)
	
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

def Import_File(address,Home):  #Function to import CATPART files (CAD model).
	base.Clear()
	base.Open(address)

def Transfrom_Part(COG) : #Function to identify the top and bottom faces of the model for application of boundary condition
	part = base.CollectEntities(0, None, "ANSAPART")
	COG = base.GetPartCogAndPrincipalInertiaVectors(part[0])
	base.TranslatePart(part[0], "MOVE", -COG[0],-COG[1],-COG[2])
	flag=0
	for i in  base.CollectEntities(0, None, "FACE"):
		flag+=1
		(x, y, z) = base.Cog(i)
		b= np.array([[i._id, x,y, z,(x**2+y**2+z**2)**0.5]])
		Face_List=b if flag==1 else np.concatenate((Face_List,b), axis=0)
	DisMax=np.zeros(3)
	for i in range(1,4):
		DisMax[i-1]=np.power(np.sum(np.power(Face_List[Face_List[:,i].argsort()][0,1:4]-Face_List[Face_List[:,i].argsort()][-1,1:4],2)),0.5)
	PartAxis=np.argmax(DisMax)
	Xaxis=(100,0,0,-100,0,0)
	Yaxis=(0,100,0,0,-100,0)
	AX={1:Xaxis, 0: Yaxis}
	if PartAxis != 2:
		(rx1,ry1,rz1,rx2,ry2,rz2)=AX[PartAxis]
		base.RotatePart(part[0],transformation_mode="MOVE", x1=rx1, y1=ry1, z1= rz1, x2=rx2, y2=ry2, z2= rz2, angle=90)
	for i in  base.CollectEntities(0, None, "FACE"):
		flag+=1
		(x, y, z) = base.Cog(i)
		b= np.array([[i._id, x,y, z,(x**2+y**2+z**2)**0.5]])
		Face_List=b if flag==1 else np.concatenate((Face_List,b), axis=0)
	Top_Face=int(Face_List[Face_List[:,3].argsort()][-1,0])
	Bottom_Face=int(Face_List[Face_List[:,3].argsort()][0,0])
	COG_OUT=np.concatenate(([Face_List[Face_List[:,3].argsort()][-1,1:-1]], [Face_List[Face_List[:,3].argsort()][0,1:-1]]),axis=0)
	F={Top_Face: "Top_Face", Bottom_Face: "Bottom_Face"}
	FID=[]
	for i in F:
		base.SetEntityCardValues(constants.LSDYNA, base.GetEntity(constants.LSDYNA, "FACE", i), {'Name': F[i]})
	Face_ID=[Top_Face, Bottom_Face]
	return (Face_ID,COG_OUT)	

def Shell_Mesh(Mesh_Size):  #Creates shell mesh on the outer skin 
	mesh.ApplyNewLengthToMacros(str(Mesh_Size))
	mesh.SetMeshParamTargetLength('absolute', Mesh_Size)
	mesh.CreateMapMesh()
	l=0
	FID=[]
	for i in  base.CollectEntities(0, None, "FACE"):
		k=0
		mesh_params=[[]]
		for j in base.CollectEntities(0,i, "ELEMENT_SHELL"):
			ElemQua=np.array([base.ElementQuality(j,("MIN-LEN","MAX-LEN","MINANGLE","MAXANGLE"))])
			if ElemQua!=[]:
				mesh_params=ElemQua if k==0  else np.concatenate((mesh_params,np.array(ElemQua)),axis=0)
				k+=1
			else:
				break
		if mesh_params!=[[]]:
			mesh_params=np.mean(mesh_params,axis=0)
			mesh_params_Avg=np.round([mesh_params] if l==0  else np.concatenate((mesh_params_Avg,[mesh_params]),axis=0),2)
			FID=FID+[base.GetEntityCardValues(0, i, ("ID",))['ID']]
			l+=1
		else:
			continue
	Face_Free_Mesh=list(np.where(mesh_params_Avg[:,3]<89)[0])	
	for i in Face_Free_Mesh:
		base.Or(base.GetEntity(0,"FACE",FID[i]))
		mesh.EraseMesh()
	base.All()
	mesh.CreateFreeMesh()
	
def Tetra_Mesh():  #tetra meshing over the entire volume.
	mesh.TetraFEM(base.GetEntity(constants.LSDYNA, "VOLUME", 1))
	
def Create_Func_Material(inc_mat, inc_mod, end_time, max_disp):  #Creates Material card, define curves (behaviour and displacement/move), section_shell, and section_solid.
	Behaviour=base.CreateEntity(constants.LSDYNA, "DEFINE_CURVE", {'Name': 'Behaviour', 'LCID': 1001})
	base.AddToInclude(inc_mat, Behaviour)
	base.SetLoadCurveData(Behaviour,((0,0),(1,100)))
	Move=base.CreateEntity(constants.LSDYNA, "DEFINE_CURVE", {'Name': 'Move', 'LCID': 1002})
	base.AddToInclude(inc_mod, Move)
	base.SetLoadCurveData(Move,((0,0),(end_time,max_disp)))
	vals = {'Name': 'MATERIAL', 'MID': 101, "RO": 7.82e-6, "E":210, "PR": 0.3, "LCSS": 1001}
	MAT=base.CreateEntity(constants.LSDYNA, "MAT24 MAT_PIECEWISE_LINEAR_PLASTICITY", vals)
	base.AddToInclude(inc_mat, MAT)
	for i in base.CollectEntities(constants.LSDYNA,None,"__PROPERTIES__"):
		base.SetEntityCardValues(constants.LSDYNA,i,{"MID": 101 })
	base.DeleteEntity(base.CollectEntities(constants.LSDYNA,None,"MAT1 MAT_ELASTIC"))
	base.SetEntityCardValues(constants.LSDYNA,base.CollectEntities(constants.LSDYNA,None,"MAT24 MAT_PIECEWISE_LINEAR_PLASTICITY")[0],{"MID": 1,"DEFINED":"YES"})	
	base.CreateEntity(constants.LSDYNA, "HOURGLASS", {"HGID":8, "HIQ":8, "QM":0.1, "IBQ":0, "Q1":1.5, "Q2":0.06, "QB":0.1, "QW":0.1, "Name":"HOURGLASS_SHELL"})
	base.CreateEntity(constants.LSDYNA, "HOURGLASS", {"HGID":5, "HIQ":5, "QM":0.1, "IBQ":0, "Q1":1.5, "Q2":0.06, "Name":"HOURGLASS_SOLID"})
	
	section_shell=base.CollectEntities(constants.LSDYNA,None, "SECTION_SHELL")[0]
	base.SetEntityCardValues(constants.LSDYNA, section_shell ,{'PID':1, 'MID':1,  'HGID':8, 'ELFORM':16, 'SHRF':0.8333,  'NIP':3, 'PROPT':1.0, 'T1':0.1 })
	base.AddToInclude(inc_mod, section_shell)
	section_solid=base.CollectEntities(constants.LSDYNA,None, "SECTION_SOLID")[0]
	base.SetEntityCardValues(constants.LSDYNA, section_solid ,{'PID':2, 'MID':1, 'HGID':5, 'ELFORM':13})
	base.AddToInclude(inc_mod, section_solid)
	
def CreateBC(Face_Name, Face_ID, inc_mod): #Creates node sets at top and bottom of the model and applies fixed and prescribed motion boundary
	for i in [0,1]:
		Face_Nodes=base.CollectEntities(constants.LSDYNA,base.GetEntity(constants.LSDYNA, "FACE",Face_ID[i]),'NODE')
		set1 = base.CreateEntity(constants.LSDYNA, "SET", {'SID': i+1, 'Name': "Node_SET_"+Face_Name[i], "OUTPUT TYPE": "SET_NODE"})
		base.AddToSet(set1, Face_Nodes)
		base.AddToInclude(inc_mod,set1)		
	
	bottom_bc=base.CreateEntity(constants.LSDYNA,"BOUNDARY_SPC(SET)",{"NSID":2, "c":123456, "Name":"FIXED_BOTTOM_NODES"})
	base.AddToInclude(inc_mod,bottom_bc)
	top_bc=base.CreateEntity(constants.LSDYNA,"BOUNDARY_SPC(SET)",{"NSID":1, "c":12456, "Name":"FIXED_TOP_NODES"})
	base.AddToInclude(inc_mod,top_bc)
	top_motion=base.CreateEntity(constants.LSDYNA,"BOUNDARY_PRESCRIBED_MOTION",{"by":"set","Set/Box":"_SET","NSID":1, "DOF": "3 Z-tra","VAD": "2 Disp", "LCID":1002, "SF":1, "Name":"MOVE_TOP_NODES"})
	base.AddToInclude(inc_mod,top_motion)
		
def database_control_options(Extenso_Dist, Mesh_Size, Home, end_time, inc_mod, inc_db):  #Function defines the database (output) and control settings
	part = base.CollectEntities(0, None, "ANSAPART")
	COG = base.Cog(part[0])
	z=Extenso_Dist/2
	coordinates=[[COG[0],COG[1],COG[2]+z], [COG[0],COG[1],COG[2]-z]]
	nodes=base.NearestNode(coordinates, Mesh_Size)
	DB_NODE=base.CreateEntity(constants.LSDYNA,"DATABASE_HISTORY_NODE",{"NODE1":nodes[0]._id, "NODE2":nodes[1]._id, "Name": "Database History Node"}) 
	base.AddToInclude(inc_mod, DB_NODE)
	DPART=base.CreateEntity(constants.LSDYNA,"DATABASE_EXTENT_D3PART", {"Name":"Extent_D3PART", 'NEIPH':19, 'NEIPS':10, 'MAXINT':5, 'STRFLG':1, 'SIGFLG':1, 'EPSFLG':1, 'RLTFLG':1, 'ENGFLG':1, 'IEVERP':1, 'SHGE':1, 'STSSZ':1, 'NINTSLD':1})
	base.AddToInclude(inc_db, DPART)
	
	set2 = base.CreateEntity(constants.LSDYNA, "SET", {'SID': 3, 'Name': "cross_section_plane", "OUTPUT TYPE": "SET_PART"})
	base.AddToSet(set2, part[0])
	base.AddToInclude(inc_mod, set2)
	DB_PLANE=base.CreateEntity(constants.LSDYNA, "DATABASE_CROSS_SECTION_PLANE", {"Name": "cross_section_centre_pos", "PSID":3, "XCT":-(COG[0]+5), "YCT": COG[1]+15, "ZCT":COG[2], "XCH":-(COG[0]+5), "YCH":COG[1]+15, "ZCH":COG[2]+1, "RADIUS":0, "XHEV":-(COG[0]+5), "YHEV": -(COG[1]+15), "ZHEV":COG[2], "LENL": 30, "LENM":10, "ITYPE": "Rig.Body", "ID":0})
	base.AddToInclude(inc_mod, DB_PLANE)
	DB_OPTIONS=base.CreateEntity(constants.LSDYNA,"DATABASE",{})
	base.InputLSDyna(filename=Home+"database_parameters.key", model_action="merge_model", header="merge")
	base.AddToInclude(inc_db, DB_OPTIONS)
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
	
def Dyna_File_Gen(Home,File_Name,Mesh_Size,OutputFolder, Extenso_Dist, end_time, max_disp,dis_inc): #function to generate the dyna files
	filename=os.path.splitext(File_Name)[0]
	Face_Name=['Top_Face', 'Bottom_Face']
	Import_File(Home+File_Name,Home)
	mesh.ReadMeshParams(Home+"Mesh_Parameters_Crash.ansa_mpar")
	(Face_ID,COG)=Transfrom_Part(COG=0)
	Shell_Mesh(Mesh_Size)
	Tetra_Mesh()
	INC_MAT=base.CreateEntity(constants.LSDYNA, "INCLUDE", {'Name':filename+'_MAT.key'})
	INC_MOD=base.CreateEntity(constants.LSDYNA, "INCLUDE", {'Name':filename+'_MODEL.key'})
	INC_DB=base.CreateEntity(constants.LSDYNA, "INCLUDE", {'Name':filename+'_CONTROLCARDS_DB_PARAM.key'})
	Create_Func_Material(INC_MAT, INC_MOD, end_time, max_disp)
	CreateBC(Face_Name, Face_ID, INC_MOD)
	database_control_options(Extenso_Dist, Mesh_Size, Home, end_time, INC_MOD, INC_DB)
	node=base.CollectEntities(constants.LSDYNA, None, 'NODE')
	base.AddToInclude(INC_MOD,node)
	element_shell=base.CollectEntities(constants.LSDYNA, None, 'ELEMENT_SHELL')
	base.AddToInclude(INC_MOD,element_shell)
	element_solid=base.CollectEntities(constants.LSDYNA, None, 'ELEMENT_SOLID')
	base.AddToInclude(INC_MOD,element_solid)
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
		Dyna_File_Gen(Home,File_Name,Mesh_Size,OutputFolder, Extenso_Dist, end_time, max_disp,DIS_INC)	
	
	
if base.CurrentDeck() !=constants.LSDYNA:
	base.SetCurrentDeck(constants.LSDYNA)	
add_function_name()

