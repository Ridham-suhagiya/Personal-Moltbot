import React, { useState, useEffect, useCallback } from 'react';
import { StyleSheet, View, Text, Platform, KeyboardAvoidingView, ActivityIndicator } from 'react-native';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import { GiftedChat, Bubble, InputToolbar, Send, SystemMessage } from 'react-native-gifted-chat';
import { Ionicons } from '@expo/vector-icons';
import { database } from './firebaseConfig';
import { ref, push, onChildAdded, onChildChanged } from 'firebase/database';

export default function App() {
  const [messages, setMessages] = useState([]);
  const [userId, setUserId] = useState("mobile_user_" + Math.floor(Math.random() * 1000));
  const [isTyping, setIsTyping] = useState(false);

  useEffect(() => {
    console.log("My User ID:", userId);

    const messagesRef = ref(database, 'messages/inbox');
    
    // Function to handle incoming data
    const handleSnapshot = (snapshot) => {
      const data = snapshot.val();
      const key = snapshot.key;
      
      // If the message is a REPLY from the bot to US
      if (data.status === 'responded' && data.user_id === userId) {
         setIsTyping(false); // Stop typing indicator
         const botMessage = {
            _id: key + "_reply",
            text: data.response,
            createdAt: new Date(data.responded_at ? data.responded_at * 1000 : Date.now()),
            user: {
              _id: 2,
              name: 'Personal Bot',
              avatar: 'https://ui-avatars.com/api/?name=Personal+Bot&background=0D8ABC&color=fff', 
            },
         };
         
         setMessages(previousMessages => {
             if (previousMessages.some(m => m._id === botMessage._id)) {
                 return previousMessages;
             }
             return GiftedChat.append(previousMessages, [botMessage]);
         });
      }
    };

    // Listen for NEW messages
    const addedUnsub = onChildAdded(messagesRef, (snapshot) => {
        const data = snapshot.val();
        if (data.user_id === userId) {
             // If we see our own pending message, ensure it's displayed (logic handled by onSend usually)
             // But we can trigger typing indicator here if status is pending
             if (data.status === 'pending') {
                 setIsTyping(true);
             }
             handleSnapshot(snapshot);
        }
    });

    // Listen for UPDATES
    const changedUnsub = onChildChanged(messagesRef, handleSnapshot);

    return () => {
       // cleanup
    };
  }, [userId]);

  const onSend = useCallback((newMessages = []) => {
    setMessages(previousMessages => GiftedChat.append(previousMessages, newMessages));
    setIsTyping(true); // Assume bot starts processing
    
    const msg = newMessages[0];
    
    const messagesRef = ref(database, 'messages/inbox');
    push(messagesRef, {
      user_id: userId,
      text: msg.text,
      status: "pending",
      timestamp: Date.now() / 1000,
      createdAt: Date.now() 
    });
    
  }, [userId]);

  // --- UI RENDER HELPERS ---

  const renderBubble = (props) => (
    <Bubble
        {...props}
        wrapperStyle={{
            right: {
                backgroundColor: '#007AFF', // iOS Blue
                borderTopRightRadius: 4,
                borderBottomRightRadius: 16,
                borderBottomLeftRadius: 16,
                borderTopLeftRadius: 16,
            },
            left: {
                backgroundColor: '#E5E5EA', // iOS Gray
                borderTopLeftRadius: 4,
                borderBottomRightRadius: 16,
                borderBottomLeftRadius: 16,
                borderTopRightRadius: 16,
            },
        }}
        textStyle={{
            right: { color: '#fff' },
            left: { color: '#000' },
        }}
    />
  );

  const renderInputToolbar = (props) => (
    <InputToolbar
        {...props}
        containerStyle={{
            backgroundColor: '#ffffff',
            borderTopWidth: 0,
            padding: 8,
            shadowColor: "#000",
            shadowOffset: { width: 0, height: -2 },
            shadowOpacity: 0.1,
            shadowRadius: 3,
            elevation: 5,
        }}
        primaryStyle={{
            backgroundColor: '#F2F2F7',
            borderRadius: 20,
            paddingHorizontal: 10,
            borderWidth: 1,
            borderColor: '#E5E5EA',
            alignItems: 'center', // Center vertically
        }}
    />
  );

  const renderSend = (props) => (
      <Send {...props}>
          <View style={{ marginRight: 10, marginBottom: 0, justifyContent: 'center', height: '100%' }}>
              <Ionicons name="send" size={24} color="#007AFF" />
          </View>
      </Send>
  );

  const renderLoading = () => (
      <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#007AFF" />
      </View>
  );

  return (
    <SafeAreaProvider>
        <SafeAreaView style={styles.container} edges={['top', 'left', 'right']}>
            
            {/* Custom Header */}
            <View style={styles.header}>
                <View style={styles.avatarContainer}>
                    <Text style={styles.avatarText}>🤖</Text>
                </View>
                <View>
                    <Text style={styles.headerTitle}>Personal Bot</Text>
                    <Text style={styles.headerSubtitle}>
                        {isTyping ? "Typing..." : "Online"}
                    </Text>
                </View>
            </View>

            <GiftedChat
                messages={messages}
                onSend={messages => onSend(messages)}
                user={{ _id: 1 }}
                renderBubble={renderBubble}
                renderInputToolbar={renderInputToolbar}
                renderSend={renderSend}
                renderLoading={renderLoading}
                isTyping={isTyping}
                alwaysShowSend
                scrollToBottom
                placeholder="Type a message..."
            />
            {Platform.OS === 'android' && <KeyboardAvoidingView behavior="padding" />}
        </SafeAreaView>
    </SafeAreaProvider>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#F2F2F7',
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 3,
    elevation: 3,
    zIndex: 10,
  },
  avatarContainer: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: '#F2F2F7',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  avatarText: {
    fontSize: 24,
  },
  headerTitle: {
    fontSize: 17,
    fontWeight: '600',
    color: '#000',
  },
  headerSubtitle: {
    fontSize: 12,
    color: '#34C759', // Green for online
    marginTop: 2,
  },
  loadingContainer: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  }
});
