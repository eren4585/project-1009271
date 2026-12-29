document.getElementById("medicineForm").addEventListener("submit", async function(event) {
    event.preventDefault();

    const response = await fetch("/medicines", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            name: document.getElementById("medicineName").value,
            price: Number(document.getElementById("price").value),
            stock: Number(document.getElementById("stock").value)
        })
    });

    if (response.ok) {
        window.location.reload();
    } else {
        alert("Medicine could not be added");
    }
});