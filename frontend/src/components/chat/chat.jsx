import { useState, useRef} from "react";
import "./styles.css";
import "@chatscope/chat-ui-kit-styles/dist/default/styles.min.css";
import DataGrid from "../grid/grid";
import {
    MainContainer,
    ChatContainer,
    MessageList,
    Message,
    MessageInput,
} from "@chatscope/chat-ui-kit-react";

function Chat({onSend}) {
    // message state
    const [messages, setMessages] = useState([{ 
        message: "Hi, please explain which data you need! If anything goes wrong just tell me and I will correct my mistake! \n\nTry statements like: \nPlease give me all protein concentration data you got for the first GMP batch", 
        sender: "assistant",
    }]);


    // handle submit of user message
    const handleSubmit = (text) => {
        if (!text.trim()) return;

        // Render the user's message and set the state via setMessages
        const newMessage = {
            message: text,
            sender:"user", 
            direction: "outgoing", 
        };
        const newMessages = [...messages, newMessage];
        setMessages((prev) => (newMessages));

        // Call the onSend function passed as a prop to get + render response
        onSend(newMessages, setMessages);
    };


    return (
        <MainContainer style={{ height: "100%", width: "100%"}}>
            <ChatContainer>
                <MessageList>
                    {messages.map((msg, i) => (
                        <Message
                            key={i}
                            model={{
                                message: msg.message,
                                direction: msg.direction || "incoming",
                                position: "single",
                            }}
                        >
                            {/* {(msg.rowData) && <Message.CustomContent>{JSON.stringify(msg.rowData)}</Message.CustomContent>} */}
                            {(msg.rowData) && <Message.CustomContent>
                                <DataGrid 
                                    columnDefs={msg.columnDefs}
                                    rowData={msg.rowData}
                                />
                            </Message.CustomContent>}
                        </Message>
                    ))}
                </MessageList>
                <MessageInput placeholder="Type message here" onSend={handleSubmit} />
            </ChatContainer>
        </MainContainer>
    );
}

export default Chat;