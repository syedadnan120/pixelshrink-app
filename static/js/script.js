document.getElementById('imageForm').onsubmit = async (e) => {
    e.preventDefault();
    let formData = new FormData(e.target);

    const response = await fetch('/convert', {
        method: 'POST',
        body: formData
    });

    if(response.status === 200){
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'images.zip';
        document.body.appendChild(a);
        a.click();
        a.remove();
    } else {
        alert(await response.text());
    }
};
