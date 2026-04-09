const video = document.getElementById("video");

navigator.mediaDevices.getUserMedia({ video: true })
.then(stream => video.srcObject = stream);

function capture() {
    let canvas = document.createElement("canvas");
    canvas.width = 400;
    canvas.height = 300;
    canvas.getContext("2d").drawImage(video, 0, 0);
    return canvas.toDataURL("image/jpeg");
}

function register() {
    let result = document.getElementById("result");
    result.innerText = "⏳ Registering...";

    fetch("/register", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            name: document.getElementById("name").value,
            uid: document.getElementById("uid").value,
            image: capture()
        })
    })
    .then(res => res.json())
    .then(data => {
        result.innerText = "✅ Registered!";
    });
}

function recognize() {
    let result = document.getElementById("result");
    result.innerText = "⏳ Recognizing...";

    fetch("/recognize", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            image: capture()
        })
    })
    .then(res => res.json())
    .then(data => {
        if(data.status === "success"){
            result.innerText =
                "👤 " + data.name + " (" + data.uid + ") | " + data.confidence + "%";
        } else {
            result.innerText = "❌ Unknown Person";
        }
    });
}