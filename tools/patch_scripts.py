"""Applies the More Home Bases edits to your own copy of the NFF 2.8.6b scripts.
usage: patch_scripts.py <NFF script source folder> <output folder>"""
import sys
S,O=sys.argv[1:3]
def rd(n):return open(f'{S}/{n}','rb').read().decode('latin1').replace('\r\n','\n')
def wr(n,t):open(f'{O}/{n}','wb').write(t.replace('\n','\r\n').encode('latin1'))
def rep(t,a,b):assert t.count(a)==1,(t.count(a),a);return t.replace(a,b)
n='nwsFollowerHomeScript.psc';t=rd(n)
t=rep(t,'''; remote send from controller (future feature)
Event OnUpdate()
	CacheAliases()
EndEvent
''','''; [More Home Bases] work/relax switches for bases 21 and up (0-19 still use the properties above)
Int[] Property nwsExtraWorkSet Auto Hidden
Int[] Property nwsExtraPlaySet Auto Hidden

; remote send from controller, runs on every game load
Event OnUpdate()
	UpgradeBases()
	CacheAliases()
EndEvent

; [More Home Bases] reads the extra markers from the add-on plugin and grows the
; base lists once, keeping every existing base. Without the plugin it stays at 20.
Function UpgradeBases()
	Formlist addHome = Game.GetFormFromFile(0x800, "nwsFF_MoreHomeBases.esp") as Formlist
	Formlist addWork = Game.GetFormFromFile(0x801, "nwsFF_MoreHomeBases.esp") as Formlist
	Formlist addPlay = Game.GetFormFromFile(0x802, "nwsFF_MoreHomeBases.esp") as Formlist

	int newMax = 20
	if addHome && addWork && addPlay
		newMax = 20 + addHome.GetSize()
		if newMax > 128
			newMax = 128
		endif
	endif

	if newMax > 20
		if nwsHomeMarkers.Length < 128
			GrowBaseLists()
		endif

		int index = 20
		While index < newMax
			nwsHomeMarkers[index] = addHome.GetAt(index - 20) as ObjectReference
			nwsWorkMarkers[index] = addWork.GetAt(index - 20) as ObjectReference
			nwsPlayMarkers[index] = addPlay.GetAt(index - 20) as ObjectReference
			index += 1
		EndWhile
	endif

	if maxBases != newMax
		if mcmScript.baseChoice >= newMax
			mcmScript.baseChoice = 0
		endif
		maxBases = newMax
		Debug.Trace("[More Home Bases] NFF home bases available: " + newMax)
	endif
EndFunction

Function GrowBaseLists()
	ObjectReference[] newHome = new ObjectReference[128]
	ObjectReference[] newWork = new ObjectReference[128]
	ObjectReference[] newPlay = new ObjectReference[128]
	Int[] newLocSet = new Int[128]
	String[] newNames = new String[128]
	String[] newHomeLoc = new String[128]
	String[] newWorkLoc = new String[128]
	String[] newPlayLoc = new String[128]

	int oldSize = nwsHomeMarkers.Length
	int index = 0
	While index < 128
		if index < oldSize
			newHome[index] = nwsHomeMarkers[index]
			newWork[index] = nwsWorkMarkers[index]
			newPlay[index] = nwsPlayMarkers[index]
			newLocSet[index] = nwsHomeLocSet[index]
			newNames[index] = nwsHBNames[index]
			newHomeLoc[index] = nwsHomeLocNames[index]
			newWorkLoc[index] = nwsWorkLocNames[index]
			newPlayLoc[index] = nwsPlayLocNames[index]
		else
			newNames[index] = "None"
			newHomeLoc[index] = "None"
			newWorkLoc[index] = "None"
			newPlayLoc[index] = "None"
		endif
		index += 1
	EndWhile

	nwsExtraWorkSet = new Int[128]
	nwsExtraPlaySet = new Int[128]
	nwsWorkMarkers = newWork
	nwsPlayMarkers = newPlay
	nwsHomeLocSet = newLocSet
	nwsHBNames = newNames
	nwsHomeLocNames = newHomeLoc
	nwsWorkLocNames = newWorkLoc
	nwsPlayLocNames = newPlayLoc
	nwsHomeMarkers = newHome ; last, because its size marks the upgrade as done
EndFunction
''')
t=rep(t,'''Int Function GetMarkerFlag(int myHQ, bool isPlay = False)
''','''Int Function GetMarkerFlag(int myHQ, bool isPlay = False)
	if myHQ >= 20 ; [More Home Bases]
		if isPlay
			return nwsExtraPlaySet[myHQ]
		endif
		return nwsExtraWorkSet[myHQ]
	endif

''')
t=rep(t,'''Function SetMarkerFlag(int myFlag, int myHQ, bool isPlay = False)
''','''Function SetMarkerFlag(int myFlag, int myHQ, bool isPlay = False)
	if myHQ >= 20 ; [More Home Bases] the AI packages check if the marker is enabled
		ObjectReference extraMarker = nwsWorkMarkers[myHQ]
		if isPlay
			extraMarker = nwsPlayMarkers[myHQ]
			nwsExtraPlaySet[myHQ] = myFlag
		else
			nwsExtraWorkSet[myHQ] = myFlag
		endif
		if myFlag == 1
			extraMarker.EnableNoWait()
		else
			extraMarker.DisableNoWait()
		endif
		return
	endif

''')
wr(n,t)
n='nwsFollowerStorageScript.psc';t=rd(n)
t=rep(t,'''		int index = 0
		bool doStop = False
		While (index < 20) && (!doStop)''','''		int index = 0
		int maxNumBases = homeScript.maxBases ; [More Home Bases] was fixed at 20
		bool doStop = False
		While (index < maxNumBases) && (!doStop)''');wr(n,t)
n='nwsFollowerUILIBScript.psc';t=rd(n)
a=t.index('Function UIHomeBase()');b=t.index('EndFunction',a)+len('EndFunction')
new='''Function UIHomeBase()
	; [More Home Bases] lists only the bases that are set up, sized to fit
	int maxNumBases = homeScript.maxBases
	int[] baseIndexes = Utility.CreateIntArray(maxNumBases)
	int usedCount = 0
	int hInd = 0
	While hInd < maxNumBases
		if homeScript.nwsHomeLocSet[hInd] == 1
			baseIndexes[usedCount] = hInd
			usedCount += 1
		endif
		hInd += 1
	EndWhile

	int removePick = usedCount + 1
	int backPick = usedCount + 2
	UIChoices = Utility.CreateStringArray(usedCount + 3)
	UIChoices[0] = "$FF_Exit"

	string homeName
	int hLoc = -1
	if UIActor.IsInFaction(varScript.nwsFF_HomeFac)
		hLoc = UIActor.GetFactionRank(varScript.nwsFF_HomeFac) as int
	endif

	int listPos = 0
	While listPos < usedCount
		hInd = baseIndexes[listPos]
		if hInd < 9
			homeName = "0" + (hInd + 1) + " - " + homeScript.nwsHBNames[hInd]
		else
			homeName = (hInd + 1) + " - " + homeScript.nwsHBNames[hInd]
		endif
		if hLoc == hInd
			homeName += " (current)"
		endif
		UIChoices[listPos + 1] = homeName
		listPos += 1
	EndWhile
	UIChoices[removePick] = "$FF_FolBaseRemSel"
	UIChoices[backPick] = "$FF_Back"

	int totalSlots = homeScript.maxHomeSlots
	int emptySlots = totalSlots - homeScript.nwsBaseTotal

	UIPick = ((self as form) as UILIB_1).ShowList("Set Home Base (" + emptySlots + " slots left)", UIChoices, 0, 0)

	if UIPick > 0
		if UIPick == removePick
			if UIActor.IsInFaction(varScript.nwsFF_HomeFac)
				homeScript.SetFollowerHome(0, UIActor, True)
				UINotifyPlayer("$FF_FolBaseRemove", 3)
			endif
		elseif UIPick == backPick
			if UIType == 6
				UIOpenHistory()
			elseif UIType == 3
				UIFavoriteAction(favPick)
			else
				UICmdOneMenu(UIActor)
			endif
		else
			homeScript.SetFollowerHome(baseIndexes[UIPick - 1], UIActor, False)
			UINotifyPlayer("$FF_FolAssignBase", 3)
		endif
	endif
EndFunction'''
t=t[:a]+new+t[b:];wr(n,t)
