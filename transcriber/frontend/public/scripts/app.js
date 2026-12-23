const treeContainer = document.querySelector("#folder-tree");
const jobsContainer = document.querySelector("#jobs");
const message = document.querySelector("#message");

function showMessage(text, kind = "success") {
    message.textContent = text;
    message.className = `alert alert-${kind}`;
}

function renderTree(nodes, parent = treeContainer, prefix = "") {
    let folderDuration = 0;
    nodes.forEach((node, index) => {
        const isLast = index === nodes.length - 1;
        const branch = isLast ? "└── " : "├── ";
        const path = prefix ? `${prefix}/${node.name}` : node.name;
        if (node.type === "folder") {
            const details = document.createElement("details");
            const summary = document.createElement("summary");
            summary.innerHTML = `
                <span class="tree-branch">${branch}</span>
                <span class="icon tree-folder-icon">
                    <svg class="tree-folder-icon-closed" aria-hidden="true" focusable="false" viewBox="0 0 640 640">
                        <path d="M128 464L512 464C520.8 464 528 456.8 528 448L528 208C528 199.2 520.8 192 512 192L362.7 192C345.4 192 328.5 186.4 314.7 176L276.3 147.2C273.5 145.1 270.2 144 266.7 144L128 144C119.2 144 112 151.2 112 160L112 448C112 456.8 119.2 464 128 464zM512 512L128 512C92.7 512 64 483.3 64 448L64 160C64 124.7 92.7 96 128 96L266.7 96C280.5 96 294 100.5 305.1 108.8L343.5 137.6C349 141.8 355.8 144 362.7 144L512 144C547.3 144 576 172.7 576 208L576 448C576 483.3 547.3 512 512 512z"/>
                    </svg>
                    <svg class="tree-folder-icon-open" aria-hidden="true" focusable="false" viewBox="0 0 640 640">
                        <path d="M129.5 464L179.5 304L558.9 304L508.9 464L129.5 464zM320.2 512L509 512C530 512 548.6 498.4 554.8 478.3L604.8 318.3C614.5 287.4 591.4 256 559 256L179.6 256C158.6 256 140 269.6 133.8 289.7L112.2 358.4L112.2 160C112.2 151.2 119.4 144 128.2 144L266.9 144C270.4 144 273.7 145.1 276.5 147.2L314.9 176C328.7 186.4 345.6 192 362.9 192L480.2 192C489 192 496.2 199.2 496.2 208L544.2 208C544.2 172.7 515.5 144 480.2 144L362.9 144C356 144 349.2 141.8 343.7 137.6L305.3 108.8C294.2 100.5 280.8 96 266.9 96L128.2 96C92.9 96 64.2 124.7 64.2 160L64.2 448C64.2 483.3 92.9 512 128.2 512L320.2 512z"/>
                    </svg>
                </span>
                <span>${node.name}</span>
                <span class="tree-folder-duration"></span>`;
            
            summary.addEventListener("click", (event) => {                
                if (!event.ctrlKey && !event.altKey && !event.shiftKey) return;

                event.preventDefault();

                if (event.ctrlKey) { // Select/Deselect all checkboxes in the folder
                    const allChecked = details.dataset.all === "true";
                    details.querySelectorAll(".video-check:not(:disabled)").forEach((checkbox) => {
                        checkbox.checked = !allChecked;
                    });
                    details.dataset.all = !allChecked;
                } else if (event.altKey) { // Toggle the selected checkbox
                    details.querySelectorAll(".video-check:not(:disabled)").forEach((checkbox) => {
                        checkbox.checked = !checkbox.checked;
                    });
                } else if (event.shiftKey) { // Expand/Close all folders in the tree
                    const expandAll = !details.open;
                    details.open = expandAll;
                    details.querySelectorAll("details").forEach((childDetails) => {
                        childDetails.open = expandAll;
                    });
                }
                updateSelectedCount();
            });
            details.append(summary);
            const children = document.createElement("div");
            children.className = "tree-children";
            let subtreeDuration = renderTree(node.children, children, path);
            folderDuration += subtreeDuration;
            summary.querySelector(".tree-folder-duration").textContent = subtreeDuration ? formatDuration(subtreeDuration) : "";
            details.append(children);
            parent.append(details);
        } else {
            const label = document.createElement("label");
            label.className = "tree-file";
            label.innerHTML = `
                <span class="tree-branch">${branch}</span>
                <input class="video-check" type="checkbox" value="${node.path}" ${node.status === "completed" ? "disabled" : ""}>
                <span class="icon tree-file-icon">
                    ${node.type === "file/video"
                        ? `<svg viewBox="0 0 640 640"><path d="M192 112L304 112L304 200C304 239.8 336.2 272 376 272L464 272L464 512C464 520.8 456.8 528 448 528L192 528C183.2 528 176 520.8 176 512L176 128C176 119.2 183.2 112 192 112zM352 131.9L444.1 224L376 224C362.7 224 352 213.3 352 200L352 131.9zM192 64C156.7 64 128 92.7 128 128L128 512C128 547.3 156.7 576 192 576L448 576C483.3 576 512 547.3 512 512L512 250.5C512 233.5 505.3 217.2 493.3 205.2L370.7 82.7C358.7 70.7 342.5 64 325.5 64L192 64zM208 352L208 448C208 465.7 222.3 480 240 480L336 480C353.7 480 368 465.7 368 448L368 424L403 459C406.2 462.2 410.5 464 415 464C424.4 464 432 456.4 432 447L432 352.9C432 343.5 424.4 335.9 415 335.9C410.5 335.9 406.2 337.7 403 340.9L368 375.9L368 351.9C368 334.2 353.7 319.9 336 319.9L240 319.9C222.3 319.9 208 334.2 208 351.9z"/></svg>`
                        : node.type === "file/audio"
                            ? `<svg viewBox="0 0 640 640"><path d="M192 112L304 112L304 200C304 239.8 336.2 272 376 272L464 272L464 512C464 520.8 456.8 528 448 528L192 528C183.2 528 176 520.8 176 512L176 128C176 119.2 183.2 112 192 112zM352 131.9L444.1 224L376 224C362.7 224 352 213.3 352 200L352 131.9zM192 64C156.7 64 128 92.7 128 128L128 512C128 547.3 156.7 576 192 576L448 576C483.3 576 512 547.3 512 512L512 250.5C512 233.5 505.3 217.2 493.3 205.2L370.7 82.7C358.7 70.7 342.5 64 325.5 64L192 64zM349.9 331.6C345.2 341.6 349.6 353.5 359.6 358.2C378.8 367.1 392 386.5 392 409C392 431.5 378.8 450.9 359.6 459.8C349.6 464.5 345.2 476.4 349.9 486.4C354.6 496.4 366.5 500.8 376.5 496.1C409.2 480.8 432 447.6 432 409C432 370.4 409.2 337.1 376.4 321.9C366.4 317.2 354.5 321.6 349.8 331.6zM232 369C218.7 369 208 379.7 208 393L208 425C208 438.3 218.7 449 232 449L248 449L275.2 483C278.2 486.8 282.8 489 287.7 489L288 489C296.8 489 304 481.8 304 473L304 345C304 336.2 296.8 329 288 329L287.7 329C282.8 329 278.2 331.2 275.2 335L248 369L232 369zM351.3 437C361.2 431.6 368 421 368 408.9C368 396.8 361.3 386.2 351.3 380.8C343.5 376.6 336 384.1 336 392.9L336 424.9C336 433.7 343.6 441.2 351.3 437z"/></svg>`
                            : node.type === "file/text"
                                ? `<svg viewBox="0 0 640 640"><path d="M192 112L304 112L304 200C304 239.8 336.2 272 376 272L464 272L464 512C464 520.8 456.8 528 448 528L192 528C183.2 528 176 520.8 176 512L176 128C176 119.2 183.2 112 192 112zM352 131.9L444.1 224L376 224C362.7 224 352 213.3 352 200L352 131.9zM192 64C156.7 64 128 92.7 128 128L128 512C128 547.3 156.7 576 192 576L448 576C483.3 576 512 547.3 512 512L512 250.5C512 233.5 505.3 217.2 493.3 205.2L370.7 82.7C358.7 70.7 342.5 64 325.5 64L192 64zM248 320C234.7 320 224 330.7 224 344C224 357.3 234.7 368 248 368L392 368C405.3 368 416 357.3 416 344C416 330.7 405.3 320 392 320L248 320zM248 416C234.7 416 224 426.7 224 440C224 453.3 234.7 464 248 464L392 464C405.3 464 416 453.3 416 440C416 426.7 405.3 416 392 416L248 416z"/></svg>`
                                : `<svg viewBox="0 0 640 640"><path d="M304 112L192 112C183.2 112 176 119.2 176 128L176 512C176 520.8 183.2 528 192 528L448 528C456.8 528 464 520.8 464 512L464 272L376 272C336.2 272 304 239.8 304 200L304 112zM444.1 224L352 131.9L352 200C352 213.3 362.7 224 376 224L444.1 224zM128 128C128 92.7 156.7 64 192 64L325.5 64C342.5 64 358.8 70.7 370.8 82.7L493.3 205.3C505.3 217.3 512 233.6 512 250.6L512 512C512 547.3 483.3 576 448 576L192 576C156.7 576 128 547.3 128 512L128 128z"/></svg>`
                    }
                </span>
                <span class="tree-file-name">${node.name}</span>
                <span class="tree-file-duration">${node.duration_seconds ? `${formatDuration(node.duration_seconds)}` : ""}</span>
                <span class="tree-status ${node.status}">${node.status}</span>`;
            parent.append(label);
            folderDuration += node.duration_seconds || 0;
        }
    });
    return folderDuration;
}

async function loadTree() {
    try {
        const response = await fetch("/api/tree");
        if (!response.ok) throw new Error("Unable to load videos.");

        const nodes = await response.json();
        treeContainer.replaceChildren();
        renderTree(nodes);
    } finally {
        treeContainer.querySelector(".loader")?.remove();
    }
}

async function loadJobs() {
    const response = await fetch("/api/jobs");
    const jobs = await response.json();
    jobsContainer.innerHTML = jobs.length ? jobs.map((job) => {
        const progress = Number.isFinite(job.progress)
            ? Math.min(100, Math.max(0, job.progress))
            : null;
        const progressBar = job.status === "processing" ? `
            <div class="job-progress">
                <div class="job-progress-track" role="progressbar"
                    aria-label="Transcription progress"
                    aria-valuemin="0" aria-valuemax="100"
                    ${progress === null ? "" : `aria-valuenow="${progress}"`}>
                    <div class="job-progress-fill ${progress === null ? "indeterminate" : ""}"
                        ${progress === null ? "" : `style="width: ${progress}%"`}></div>
                </div>
                <span>${progress === null
                    ? "Preparing transcription..."
                    : `${formatDuration(job.current_seconds)} / ${formatDuration(job.total_seconds)} (${Math.round(progress)}%)`}</span>
            </div>` : "";
        return `
            <div class="list-group-item">
                <div class="job-heading d-flex justify-content-between">
                    <span class="text-break">${job.path}</span>
                    <span class="badge ${job.status}">${job.status}</span>
                </div>
                ${progressBar}
            </div>`;
    }).join("") : '<div class="text-muted">No queued videos.</div>';
}

function formatDuration(seconds) {
    const totalSeconds = Math.floor(seconds || 0);
    const hours = Math.floor(totalSeconds / 3600);
    const minutes = Math.floor((totalSeconds % 3600) / 60);
    const remainder = totalSeconds % 60;
    return [hours, minutes, remainder]
        .map((part) => String(part).padStart(2, "0"))
        .join(":");
}

document.querySelector("#queue-button").addEventListener("click", async () => {
    const paths = [...document.querySelectorAll(".video-check:checked")].map((input) => input.value);
    if (!paths.length) return showMessage("Select at least one video.", "warning");
    const response = await fetch("/api/queue", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({paths})});
    if (!response.ok) return showMessage((await response.json()).detail, "danger");
    showMessage(`${paths.length} video(s) added to the queue.`);
    await loadJobs();
    await loadTree();
    updateSelectedCount();
});

treeContainer.addEventListener("change", (event) => {
    if (event.target.classList.contains("video-check")) {
        updateSelectedCount();
    }
});

function updateSelectedCount() {
    const selectedCount = document.querySelectorAll(".video-check:checked").length;
    if (selectedCount === 0) {
        document.querySelector("#selected-count").textContent = "";
    } else {
        document.querySelector("#selected-count").textContent = "(" + selectedCount + ")";
    }
}

loadTree().catch(() => showMessage("Unable to load videos.", "danger"));
loadJobs().catch(() => showMessage("Unable to load queue status.", "danger"));
setInterval(loadJobs, 1000);
