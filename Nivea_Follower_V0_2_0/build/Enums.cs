using Mutagen.Bethesda;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using System.Text.RegularExpressions;
var asm=typeof(SkyrimMod).Assembly;
foreach(var t in new Type[]{typeof(VoiceType),typeof(Quest),typeof(DialogBranch),typeof(DialogTopic),typeof(DialogResponses),typeof(Condition),typeof(ActorValue),typeof(DialogResponse)}){
Console.WriteLine(t.Name+" "+string.Join(" ",t.GetProperties().Select(p=>p.Name)));
foreach(var e in t.GetNestedTypes().Append(t).Where(t=>t.IsEnum)){
Console.WriteLine(e.Name+" "+string.Join(" ",Enum.GetNames(e).Where(n=>Enum.GetNames(e).Length<50||Regex.IsMatch(n,"^(WaitingForPlayer|IsInDialogueWithPlayer|GetIsID|GetPlayerTeammate|GetGlobalValue|GetStage|GetActorValue|GetInFaction|GetFactionRank|GetWindSpeed|IsInInterior|IsInScene|IsInCombat|GetIsVoiceType|GetIsReference|Hello|Combat|Idle|Attack|Alert|NormalToCombat|CombatToNormal|Detect|IsGreetingPlayer|IsPleasant|IsSnowing|GetCurrentTime|GetCombatState|IsRaining|GetDistance|GetInCurrentLoc|GetLineOfSight|GetInCell|GetIsCurrentWeather|GetInSameCell|IsInInterior|IsInScene|GetDead|GetIsAlerted|GetWindSpeed|GetDetected|GetRandomPercent|IsAlerted|IsSneaking|IsPlayerMovingIntoNewSpace)$")).Select(n=>n+"="+Convert.ToInt32(Enum.Parse(e,n)))));}}


