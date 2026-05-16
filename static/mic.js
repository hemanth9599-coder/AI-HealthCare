function startMic(){

const rec=new(window.SpeechRecognition||window.webkitSpeechRecognition)();

rec.onresult=function(e){
document.getElementById("msg").value=e.results[0][0].transcript;
};
rec.start();
}