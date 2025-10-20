import pandas as pd


data = pd.read_csv("mail_data.csv", encoding='latin-1')
print(data.head()) 


data = data[['Category', 'Message']]
data.columns = ['label', 'message']


data['label'] = data['label'].map({'ham': 0, 'spam': 1})


X = data['message']
y = data['label']

from sklearn.feature_extraction.text import CountVectorizer
cv = CountVectorizer()
X = cv.fit_transform(X)


from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)


from sklearn.naive_bayes import MultinomialNB
model = MultinomialNB()
model.fit(X_train, y_train)  





sample = ["Congratulations! You've won a free ticket to Bahamas. Call now!"]
sample_transformed = cv.transform(sample)
# Output probability instead of 0/1 label
proba = model.predict_proba(sample_transformed)[0]
print(f"Spam probability: {proba[1]:.4f}")