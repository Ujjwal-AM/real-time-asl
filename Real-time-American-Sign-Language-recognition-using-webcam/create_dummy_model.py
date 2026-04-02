"""Create a dummy ASL model for testing the application."""
import tensorflow as tf
import numpy as np

# Create a simple CNN model with the correct architecture
model = tf.keras.Sequential([
    tf.keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(64, 64, 3)),
    tf.keras.layers.MaxPooling2D((2, 2)),
    tf.keras.layers.Conv2D(64, (3, 3), activation='relu'),
    tf.keras.layers.MaxPooling2D((2, 2)),
    tf.keras.layers.Conv2D(128, (3, 3), activation='relu'),
    tf.keras.layers.MaxPooling2D((2, 2)),
    tf.keras.layers.Flatten(),
    tf.keras.layers.Dense(128, activation='relu'),
    tf.keras.layers.Dropout(0.5),
    tf.keras.layers.Dense(29, activation='softmax')  # 29 classes: A-Z, space, del, nothing
])

# Compile the model
model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Save the model
model.save('model/asl_model.h5')
print("✅ Dummy model created successfully at model/asl_model.h5")
print("✅ Model input shape: (None, 64, 64, 3)")
print("✅ Model output shape: (None, 29)")
print("\nNOTE: This is a dummy model for testing. It will make random predictions.")
print("For real ASL recognition, you need to train the model with actual ASL data.")
