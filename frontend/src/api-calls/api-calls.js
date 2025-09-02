export const backendUrl = import.meta.env.VITE_BACKEND_URL

const defaultHeaders = {
    'Content-Type': 'application/json'
};


export const getRequest = async (url, successFunction, ...successArgs) => {
    try {
        const response = await fetch(url, {
            method: 'GET',
            headers: defaultHeaders
        });

        if (!response.ok) {
            throw new Error(`GET ${url} failed: ${response.status}`);
        }

        const data = await response.json();
        successFunction?.(data, ...successArgs);
        return data;

    } catch (error) {
        console.error(`Error during GET request to '${url}':`, error);
        throw error;
    }
};

export const postRequest = async (url, payload, successFunction, ...successArgs) => {
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: defaultHeaders,
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            throw new Error(`POST ${url} failed: ${response.status}`);
        }

        const data = await response.json();
        successFunction?.(data, ...successArgs);
        return data;

    } catch (error) {
        console.error(`Error during POST request to '${url}':`, error);
        throw error;
    }
};






// get the materials schema for aggrid creation
export const queryData = (messages, setMessages) => {
    const url = `${backendUrl}/api/v1/llm/get-data`;
    const payload = { messages };
    const successFunction = (response) => {
        console.log(response);
        if (response) {
            const chatMessage = { 
                message: response.message, 
                columnDefs: response.columnDefs,
                rowData: response.rowData,
                sender: "assistant", 
                direction: "incoming"
            };
            setMessages((prev) => ([...prev, chatMessage ]));
        } else {
            console.error('Received no valid data object from backend. imcoming data:', response);
        }
    };

    postRequest(url, payload, successFunction);
};