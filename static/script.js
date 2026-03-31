document.addEventListener("DOMContentLoaded", () => {
    const dropZone = document.getElementById("dropZone");
    const fileInput = document.getElementById("fileInput");
    const loader = document.getElementById("loader");
    const resultCard = document.getElementById("result");
    
    // UI Elements for result
    const classificationLabel = document.getElementById("classificationLabel");
    const fullLabel = document.getElementById("fullLabel");
    const rawText = document.getElementById("rawText");
    
    // Click to upload
    dropZone.addEventListener("click", () => fileInput.click());

    // Drag events
    dropZone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropZone.classList.add("drop-zone--over");
    });

    ["dragleave", "dragend"].forEach(type => {
        dropZone.addEventListener(type, (e) => {
            dropZone.classList.remove("drop-zone--over");
        });
    });

    dropZone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropZone.classList.remove("drop-zone--over");

        if (e.dataTransfer.files.length) {
            fileInput.files = e.dataTransfer.files;
            handleUpload(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener("change", (e) => {
        if (fileInput.files.length) {
            handleUpload(fileInput.files[0]);
        }
    });

    async function handleUpload(file) {
        // UI Reset
        resultCard.classList.add("hidden");
        loader.classList.remove("hidden");
        
        const promptSpan = dropZone.querySelector('.drop-zone__prompt');
        promptSpan.textContent = `Selected: ${file.name}`;
        
        const formData = new FormData();
        formData.append("file", file);

        try {
            const response = await fetch("/upload", {
                method: "POST",
                body: formData
            });
            const resData = await response.json();
            
            if (resData.status === "success") {
                const data = resData.data;
                classificationLabel.textContent = data.classification.replace(/_/g, " ");
                fullLabel.textContent = `Matched Label: ${data.full_label}`;
                rawText.textContent = data.raw_text;
                
                resultCard.classList.remove("hidden");
                loadDocuments(); // Refresh library
            } else {
                alert(`Error: ${resData.message}`);
            }
        } catch (error) {
            alert("Upload failed. Make sure the server is running and check console.");
            console.error(error);
        } finally {
            loader.classList.add("hidden");
            promptSpan.textContent = "Drag & Drop file here or Click to upload";
        }
    }

    // Load categorized documents
    const refreshDocsBtn = document.getElementById("refreshDocsBtn");
    const categoriesContainer = document.getElementById("categoriesContainer");
    
    refreshDocsBtn.addEventListener("click", loadDocuments);
    
    function isImage(filename) {
        return /\.(jpg|jpeg|png|gif|webp)$/i.test(filename);
    }
    
    async function loadDocuments() {
        try {
            const res = await fetch("/documents");
            const data = await res.json();
            
            categoriesContainer.innerHTML = "";
            const categories = data.categories;
            
            if (Object.keys(categories).length === 0) {
                categoriesContainer.innerHTML = "<p>No documents categorized yet.</p>";
                return;
            }
            
            for (const [category, files] of Object.entries(categories)) {
                if (files.length === 0) continue;
                
                const section = document.createElement("div");
                section.className = "category-section";
                
                const header = document.createElement("div");
                header.className = "category-header";
                header.innerHTML = `<h3>${category.replace(/_/g, " ")}</h3> <span class="badge">${files.length}</span>`;
                
                const content = document.createElement("div");
                content.className = "category-content hidden";
                
                const grid = document.createElement("div");
                grid.className = "thumbnail-grid";
                
                files.forEach(file => {
                    const item = document.createElement("a");
                    item.className = "thumbnail-item";
                    item.href = `/classified_documents/${category}/${file}`;
                    item.target = "_blank";
                    
                    if (isImage(file)) {
                        const img = document.createElement("img");
                        img.src = `/classified_documents/${category}/${file}`;
                        img.loading = "lazy";
                        item.appendChild(img);
                    } else {
                        const icon = document.createElement("div");
                        icon.className = "doc-icon";
                        icon.textContent = "📄";
                        item.appendChild(icon);
                    }
                    
                    const label = document.createElement("span");
                    label.textContent = file;
                    label.className = "thumbnail-label";
                    label.title = file;
                    item.appendChild(label);
                    
                    const deleteBtn = document.createElement("button");
                    deleteBtn.className = "delete-btn";
                    deleteBtn.innerHTML = "🗑️";
                    deleteBtn.title = "Delete document";
                    deleteBtn.onclick = async (e) => {
                        e.preventDefault(); // Prevent opening link
                        e.stopPropagation();
                        if (confirm(`Are you sure you want to delete ${file}?`)) {
                            try {
                                const response = await fetch(`/documents/${category}/${file}`, {
                                    method: "DELETE"
                                });
                                const res = await response.json();
                                if (res.status === "success") {
                                    item.remove(); // Remove visually
                                    // Update counter badge
                                    const countSpan = header.querySelector('.badge');
                                    countSpan.textContent = Math.max(0, parseInt(countSpan.textContent) - 1);
                                } else {
                                    alert("Delete failed: " + res.message);
                                }
                            } catch (err) {
                                console.error(err);
                                alert("Error deleting file.");
                            }
                        }
                    };
                    item.appendChild(deleteBtn);
                    
                    grid.appendChild(item);
                });
                
                content.appendChild(grid);
                section.appendChild(header);
                section.appendChild(content);
                
                // Toggle accordion
                header.addEventListener("click", () => {
                    content.classList.toggle("hidden");
                    header.classList.toggle("active");
                });
                
                categoriesContainer.appendChild(section);
            }
        } catch (error) {
            console.error("Failed to load documents", error);
        }
    }

    // Initial load
    loadDocuments();
});
