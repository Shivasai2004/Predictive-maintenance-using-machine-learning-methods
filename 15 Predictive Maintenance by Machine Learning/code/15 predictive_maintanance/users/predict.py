from django.shortcuts import render
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn import svm
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import f1_score
from sklearn.metrics import accuracy_score
from sklearn.metrics import confusion_matrix
from sklearn.preprocessing import LabelEncoder
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestRegressor
import os
# Defer Keras/TensorFlow imports to runtime to avoid import errors at startup.
import pickle
import seaborn as sns
def predict(request):
    dataset = pd.read_csv(r"media\predictive_maintenance.csv")

    labels, count = np.unique(dataset['Failure_Type'].to_numpy().ravel(), return_counts = True)
    

    encoder1 = LabelEncoder()
    encoder2 = LabelEncoder()
    encoder3 = LabelEncoder()
    dataset['Product_ID'] = pd.Series(encoder1.fit_transform(dataset['Product_ID'].astype(str)))
    dataset['Type'] = pd.Series(encoder2.fit_transform(dataset['Type'].astype(str)))
    dataset['Failure_Type'] = pd.Series(encoder3.fit_transform(dataset['Failure_Type'].astype(str)))
    dataset.drop(['UDI', 'Target'], axis = 1,inplace=True)

    rul = dataset['Tool_wear_[min]'].to_numpy().ravel()
    Y = dataset['Failure_Type'].to_numpy().ravel()
    X = dataset[['Product_ID','Type','Air_temperature_[K]','Process_temperature_[K]','Rotational_speed_[rpm]','Torque_[Nm]']]
    indices = np.arange(X.shape[0])
    np.random.shuffle(indices)
    # X = X[indices]
    # Y = Y[indices]
    # rul = rul[indices]
    scaler = MinMaxScaler(feature_range = (0, 1))
    X = scaler.fit_transform(X)
    print("Normalize Training Features")
    print(X)

    X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size = 0.2)

    accuracy = []
    precision = []
    recall = []
    fscore = []

    def calculateMetrics(algorithm, testY, predict):
        p = precision_score(testY, predict,average='macro') * 100
        r = recall_score(testY, predict,average='macro') * 100
        f = f1_score(testY, predict,average='macro') * 100
        a = accuracy_score(testY,predict)*100
        accuracy.append(a)
        precision.append(p)
        recall.append(r)
        fscore.append(f)
        print(algorithm+" Accuracy  : "+str(a))
        print(algorithm+" Precision : "+str(p))
        print(algorithm+" Recall    : "+str(r))
        print(algorithm+" FSCORE    : "+str(f))
        conf_matrix = confusion_matrix(testY, predict)
        fig, axs = plt.subplots(1,2,figsize=(10, 3))
        ax = sns.heatmap(conf_matrix, xticklabels = labels, yticklabels = labels, annot = True, cmap="viridis" ,fmt ="g", ax=axs[0]);
        ax.set_ylim([0,len(labels)])
        axs[0].set_title(algorithm+" Confusion matrix") 

        

    svm_cls = svm.SVC(C=50)
    svm_cls.fit(X_train, y_train)
    predict = svm_cls.predict(X_test) 
    calculateMetrics("SVM Algorithm", y_test, predict)

    dt_cls = DecisionTreeClassifier()
    dt_cls.fit(X_train, y_train)
    predict =dt_cls.predict(X_test)
    calculateMetrics("Decision Tree Algorithm", y_test, predict)

    regressor = RandomForestRegressor()
    regressor.fit(X, rul)
    rf_cls = RandomForestClassifier(max_depth=10)
    rf_cls.fit(X_train, y_train)
    predict = rf_cls.predict(X_test)
    calculateMetrics("Random Forest", y_test, predict)

    knn_cls = KNeighborsClassifier(n_neighbors=2)
    knn_cls.fit(X_train, y_train)
    predict = knn_cls.predict(X_test)
    calculateMetrics("KNN", y_test, predict)

        # Import Keras/TensorFlow at runtime; show a helpful error if unavailable.
    try:
        from keras.utils import to_categorical
        from keras.layers import MaxPooling2D
        from keras.layers import Dense, Flatten
        from keras.layers import Convolution2D
        from keras.models import Sequential
        from keras.callbacks import ModelCheckpoint
    except Exception as e:
        return render(request, 'usertemplates/predict.html', {
            'error_message': 'TensorFlow/Keras not installed. Install TensorFlow (compatible with your Python) to enable CNN prediction: ' + str(e)
        })

    X_train1 = np.reshape(X_train, (X_train.shape[0], X_train.shape[1], 1, 1))
    X_test1 = np.reshape(X_test, (X_test.shape[0], X_test.shape[1], 1, 1))
    y_train1 = to_categorical(y_train)
    y_test1 = to_categorical(y_test)
    cnn_model = Sequential()
    cnn_model.add(Convolution2D(32, (1 , 1), input_shape = (X_train1.shape[1], X_train1.shape[2], X_train1.shape[3]), activation = 'relu'))
    cnn_model.add(MaxPooling2D(pool_size = (1, 1)))
    cnn_model.add(Convolution2D(16, (1, 1), activation = 'relu'))
    cnn_model.add(MaxPooling2D(pool_size = (1, 1)))
    cnn_model.add(Flatten())
    cnn_model.add(Dense(units = 256, activation = 'relu'))
    cnn_model.add(Dense(units = y_train1.shape[1], activation = 'softmax'))
    cnn_model.compile(optimizer = 'adam', loss = 'categorical_crossentropy', metrics = ['accuracy'])
    if os.path.exists("model/cnn_weights.hdf5") == False:
        model_check_point = ModelCheckpoint(filepath='model/cnn_weights.hdf5', verbose = 1, save_best_only = True)
        hist = cnn_model.fit(X_train1, y_train1, batch_size = 4, epochs = 50, validation_data=(X_test1, y_test1), callbacks=[model_check_point], verbose=1)
        f = open('model/cnn_history.pckl', 'wb')
        pickle.dump(hist.history, f)
        f.close()    
    else:
        cnn_model.load_weights("model/cnn_weights.hdf5") 
    predict = cnn_model.predict(X_test1)
    predict = np.argmax(predict, axis=1)
    y_test1 = np.argmax(y_test1, axis=1)
    calculateMetrics("CNN", y_test1, predict)

    if request.method == 'POST':
        file = request.FILES.get('file')
    
        if file:
            try:
                test_data = pd.read_csv(file)
                temp = test_data.values
    
                test_data['Product_ID'] = pd.Series(encoder1.transform(test_data['Product_ID'].astype(str)))
                test_data['Type'] = pd.Series(encoder2.transform(test_data['Type'].astype(str)))
                test_data.drop(['UDI'], axis=1, inplace=True)
                test_data.drop(['Tool_wear_[min]'], axis=1, inplace=True)
                test_data = test_data.values
                test_data = scaler.transform(test_data)
                life = regressor.predict(test_data)
                test_data = np.reshape(test_data, (test_data.shape[0], test_data.shape[1], 1, 1))
    
                predictions = []
                all_xyz = []
                all_abc = []
    
                predict = cnn_model.predict(test_data)
                for i in range(len(predict)):
                    pred = np.argmax(predict[i])
                    xyz = labels[pred]
                    abc = str(100 - (life[i] / 10)) + "\n"
                    predictions.append(pred)
                    all_xyz.append(xyz)
                    all_abc.append(abc)
    
                return render(request, 'usertemplates/predict.html', {
                    'pred': predictions,
                    'xyz': all_xyz,
                    'abc': all_abc
                })
    
            except Exception as e:
                return render(request, 'usertemplates/predict.html', {
                    'error_message': f"Error processing the file: {str(e)}"
                })
        else:
            return render(request, 'usertemplates/predict.html', {
                'error_message': "Please upload a file."
            })
    else:
        return render(request, 'usertemplates/predict.html')
