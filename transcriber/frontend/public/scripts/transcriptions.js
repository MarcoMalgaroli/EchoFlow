const treeContainer = document.querySelector("#transcription-tree");
const title = document.querySelector("#file-title");
const content = document.querySelector("#file-content");

function renderTree(nodes, parent = treeContainer) {
    nodes.forEach((node, index) => {
        const branch = index === nodes.length - 1 ? "└── " : "├── ";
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
                <span>${node.name}</span>`;
            details.append(summary);
            const children = document.createElement("div");
            children.className = "tree-children";
            renderTree(node.children, children);
            details.append(children);
            parent.append(details);
        } else {
            const button = document.createElement("button");
            button.className = "tree-file";
            button.innerHTML = `<span class="tree-branch">${branch}</span><span class="tree-file-icon">▱</span><span class="tree-file-name">${node.name}</span>`;
            button.addEventListener("click", () => loadFile(node.path));
            parent.append(button);
        }
    });
}

async function loadFile(path) {
    const response = await fetch(`/api/transcriptions/${path.split("/").map(encodeURIComponent).join("/")}`);
    title.textContent = path;
    content.textContent = response.ok ? await response.text() : "Unable to load this transcription.";
}

fetch("/api/transcriptions").then((response) => response.json()).then(renderTree);
