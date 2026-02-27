import torchvision
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor

def get_model_instance_segmentation(num_classes):
    """
    Returns a Faster R-CNN model with a ResNet50-FPN backbone,
    customized for the specified number of classes.
    """

    # Load pre-trained Faster R-CNN model
    model = torchvision.models.detection.fasterrcnn_resnet50_fpn(weights="DEFAULT")

    # Get number of input features for the classifier
    in_features = model.roi_heads.box_predictor.cls_score.in_features

    # Replace the pre-trained head with new head
    model.roi_heads.box_predictor = FastRCNNPredictor(in_features, num_classes)

    return model