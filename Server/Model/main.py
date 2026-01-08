import os
import argparse
import logging
from train import train_model, train_all_models, MODELS
from evaluate import evaluate_model, evaluate_all_models
from predict import predict_image

# Set up logging
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main entry point for the application."""
    parser = argparse.ArgumentParser(description="Crop Disease Detection System")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Train command
    train_parser = subparsers.add_parser("train", help="Train models")
    train_parser.add_argument(
        "--model", type=str, default="all", 
        choices=["all"] + list(MODELS.keys()),
        help="Model to train (default: all models)"
    )
    train_parser.add_argument(
        "--epochs", type=int, default=10,
        help="Number of training epochs"
    )
    train_parser.add_argument(
        "--lr", type=float, default=0.001,
        help="Learning rate"
    )
    train_parser.add_argument(
        "--resume", action="store_true",
        help="Resume training from checkpoint if available"
    )
    
    # Evaluate command
    eval_parser = subparsers.add_parser("evaluate", help="Evaluate models")
    eval_parser.add_argument(
        "--model", type=str, default="all",
        help="Model to evaluate (default: all models)"
    )
    eval_parser.add_argument(
        "--no-plot", action="store_true",
        help="Disable plotting"
    )
    
    # Predict command
    predict_parser = subparsers.add_parser("predict", help="Predict from an image")
    predict_parser.add_argument(
        "--image", type=str, required=True,
        help="Path to the image"
    )
    predict_parser.add_argument(
        "--model", type=str, default=None,
        help="Model to use (default: ensemble)"
    )
    predict_parser.add_argument(
        "--top-k", type=int, default=3,
        help="Number of top predictions to return"
    )
    predict_parser.add_argument(
        "--no-ensemble", action="store_true",
        help="Disable ensemble prediction"
    )
    predict_parser.add_argument(
        "--ensemble-method", type=str, default="averaging",
        choices=["averaging", "voting"], 
        help="Ensemble method"
    )
    
    args = parser.parse_args()
    
    # Setup directories
    script_dir = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.join(script_dir, "models")
    data_dir = os.path.abspath(os.path.join(script_dir, "../../Data/processed"))
    
    # Make sure the models directory exists
    os.makedirs(models_dir, exist_ok=True)
    
    # Check data directory
    if not os.path.exists(data_dir):
        logger.error(f"Data directory not found: {data_dir}")
        return
    
    # Process commands
    if args.command == "train":
        logger.info("=== Starting training ===")
        if args.model == "all":
            train_all_models(args.epochs, args.lr, models_dir, data_dir, resume=args.resume)
        else:
            train_model(args.model, args.epochs, args.lr, models_dir, data_dir, resume=args.resume)
    
    elif args.command == "evaluate":
        logger.info("=== Starting evaluation ===")
        if args.model == "all":
            evaluate_all_models(data_dir, models_dir, plot=not args.no_plot)
        else:
            evaluate_model(args.model, data_dir, models_dir, plot=not args.no_plot)
    
    elif args.command == "predict":
        logger.info(f"=== Predicting image: {args.image} ===")
        result = predict_image(
            args.image,
            args.model,
            args.top_k,
            not args.no_ensemble,
            args.ensemble_method
        )
        
        # Print top prediction
        if "ensemble_prediction" in result:
            top_pred = result["ensemble_prediction"][0]
            logger.info(f"Top prediction (ensemble): {top_pred['class_name']} ({top_pred['confidence']})")
        elif "predictions" in result:
            top_pred = result["predictions"][0]
            logger.info(f"Top prediction: {top_pred['class_name']} ({top_pred['confidence']})")
        else:
            logger.error(f"Prediction failed: {result.get('error', 'Unknown error')}")
    
    else:
        parser.print_help()

if __name__ == "__main__":
    main()