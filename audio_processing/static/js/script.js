function startProcess(step) {
    const statusElement = document.getElementById(`${step}-status`);

    let url = '';
    let data = {};
    if (step === 'record') {
        url = '/audio_processing/record/';
        statusElement.innerText = 'Recording audio...';
    } else if (step === 'transcribe') {
        url = '/audio_processing/transcribe/';
        statusElement.innerText = 'Transcribing audio...';
    } else if (step === 'respond') {
        url = '/audio_processing/respond/';
        const transcribedText = document.getElementById('transcribed-text').value;
        if (!transcribedText) {
            alert('Please enter the transcribed text.');
            return;
        }
        data = { text: transcribedText };
        statusElement.innerText = 'Generating response...';
    } else if (step === 'speak') {
        url = '/audio_processing/speak/';
        const responseText = document.getElementById('response-text').value;
        if (!responseText) {
            alert('Please enter the response text.');
            return;
        }
        data = { response: responseText };
        statusElement.innerText = 'Converting to speech...';
    }

    fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken(),
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(result => {
        if (result.status === 'success') {
            statusElement.innerText = 'Completed successfully!';
            if (step === 'transcribe') {
                document.getElementById('transcribed-text').value = result.text;
            } else if (step === 'respond') {
                document.getElementById('response-text').value = result.response;
            }
        } else {
            statusElement.innerText = 'An error occurred. Please try again.';
        }
    })
    .catch(error => {
        console.error('Error:', error);
        statusElement.innerText = 'An error occurred. Please try again.';
    });
}

function getCSRFToken() {
    const name = 'csrftoken';
    const cookies = document.cookie.split(';');
    for (let cookie of cookies) {
        cookie = cookie.trim();
        if (cookie.startsWith(name + '=')) {
            return decodeURIComponent(cookie.substring(name.length + 1));
        }
    }
    return '';
}
